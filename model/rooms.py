"""The inside of the villa, seen from above through the opened house: collections first_cut and ground_cut, and the lights lit_bed1 lit_bed2 lit_living lit_bunk lit_bed3 lit_bed4 lit_sunken.
  from rooms import build; build()   or   build(['first_cut', 'lit_bed1'])   any of those nine names, alone or together. Materials come from tex/r_*.png (rooms_tex.py cuts them out of the photos).

FLOOR PLAN, in plan.py's wall frame (x east, y north, metres; parts.wf() puts it in its true place), worked out from the room photos: photos were solved as cameras (several together where that
held, otherwise one by one from the measured windows, the 4.3 / 4.5 / 4.8 m room widths and straight edges), then floors and walls were read off them. 'sure' = how far different photos disagree.
FIRST FLOOR, finished floor z -1.10 (the photos say -1.10 to -1.17), walls cut 1.05 above it
  bed2 | living      wall x -2.43 .. -2.19   front to back wall                       sure  3 cm   doors: bed2 y -3.66..-2.76, bunk y 2.26..3.14
  living | bed1      wall x  2.13 ..  2.37   front to back wall                       sure  3 cm   door: bed1 y -3.66..-2.66; washbasin niche y .76..1.50 (sure 10 cm)
  bed2 | bathrooms   wall y   .20 ..   .34   x -6.90 .. -2.43                         sure  6 cm   door to the black bathroom x -5.22..-4.57
  black | blue bath  wall x -4.57 .. -4.46   y .34 .. 1.98                            sure  8 cm
  bathrooms | bunk   wall y  1.98 ..  2.12   x -6.90 .. -2.43                         sure 12 cm   door to the blue bathroom x -4.45..-3.82
  bed1 | bath1       wall y   .62 ..   .76   x  2.37 ..  7.15                         sure  6 cm   door to the green bathroom x 5.68..6.41
  bath1 west, north  walls x 5.44 .. 5.56, y 3.44 .. 3.56                             GUESS from the window and the size of the other bathrooms
  kitchen            what is left in the north-east corner                            GUESS, fittings too; its louvred back door x 2.55..3.40 is on photo 06901 (place not measured)
  back wall y 4.97   bunk window x -6.65..-2.62 from 1.17 above the floor, entrance door x -1.83..-.65, glazed unit x -.40..1.87            sure  6 cm
GROUND FLOOR, tiles z -4.55, timber platforms of the bedrooms z -4.37, pit z -4.95, its rim z -4.455, walls cut 1.05 above the tiles
  bed3 | lounge      wall x -2.43 .. -2.19   door y -3.45..-2.60                      sure  6 cm
  lounge | bed4      wall x  2.13 ..  2.37   door y -3.50..-2.66                      sure  6 cm
  headboard walls    y -1.08 .. -.94         bed3 x -6.90..-4.16, bed4 x 4.16..7.13   sure  6 cm   kept full height where the slatted panel hangs
  wall stubs         y -1.08 .. -.96         bed3 x -3.18..-2.43, bed4 x 2.37..3.19   sure 10 cm   behind them the dressing corners with the wardrobes
  bathrooms          bed3 x -6.90..-4.32, bed4 x 4.32..7.13, y -.94..+.45             sure 15 cm   doors in their passage side y -.85..-.10, seen only at an angle
  back wall          y .45                                                            taken from plan.py (+-10 cm); the copper wall on it is scaled as three 1.22 m sheets
"""
import sys, math, random, os, numpy as np
HERE_ = os.path.dirname(os.path.abspath(__file__)) + '/'; sys.path.insert(0, HERE_)
from kit3d import *
import kit3d as K, parts as T
from parts import M, wf, window, curtain, at as along_at
FL, GF, GP, PIT, RIM = -1.10, -4.55, -4.37, -4.95, -4.455
CUT1, CUT0, TOP1, TOP0 = FL + 1.05, GF + 1.05, 1.72, -1.42
XW, XE, YN = -6.90, 7.15, 4.97                      # inner faces of the outer walls
CUT_TALL = True                                     # wardrobes that stand against a wall on the camera's side are cut with that wall
F1, F0 = 'first_cut', 'ground_cut'
# ================================================================ materials
def pic(n, w, h, rough=.55, bump=0, tint=None, name=None): return picture('r ' + (name or n), f'tex/r_{n}.webp', (w, h), rough, tint, bump)
def mats():
    """all materials by short name"""
    m = dict(planks=pic('planks', 4.8, 4.0, .42), planks_g=pic('planks_g', 3.6, 3.2, .42), dark=pic('planks_dark', 3.6, 2.4, .3), slate=pic('slate', 2.4, 2.4, .38), gtile=pic('gtile', 2.4, 2.4, .42), btile=pic('btile', 2.4, 2.4, .4), rtile=pic('rtile', 2.4, 2.4, .5), wtile=pic('wtile', 2.4, 2.4, .5),
        kilim=pic('kilim', .80, 1.28, .95), head=pic('head', 1.85, .68, .85, .004), head_g=pic('head_g', 1.82, .68, .85, .004), pattern=pic('pattern', .52, .305, .85), green=pic('green', 1.3, 2.7, .2), black=pic('black', 1.5, 1.2, .2), blue=pic('blue', 1.7, 1.0, .2), ochre=pic('ochre', .8, 1.7, .3), grey=pic('grey', 1.7, 1.8, .2), beige=pic('beige', 1.0, 1.4, .25),
        teak=pic('teak', 2.2, .56, .45), teak_d=pic('teak_d', 2.2, .56, .42), red=pic('red', 2.2, .56, .35), walnut=pic('walnut', 2.2, .56, .35), mahog=pic('mahog', 2.2, .56, .32), stone=pic('stone', 2.6, .9, .9, .02),
        white=paint('r wall white', '#e8e6e2', .85), blue_wall=paint('r wall blue', '#93a2ac', .85), grey_wall=paint('r wall grey', '#7d817c', .85), linen=fabric('linen', '#e2e0dd', 26, .004), duvet=fabric('duvet', '#e8e6e3', 11, .010), grey_cloth=fabric('grey cloth', '#a89c90', 120, .001), mat_cloth=fabric('place mats', '#b5aca0', 160, .001), navy=fabric('navy', '#12162a', 130, .012, '#272e54'), beige_rug=fabric('beige rug', '#a98873', 160, .004), brown_rug=fabric('brown rug', '#5a3b30', 160, .008), char_rug=fabric('charcoal rug', '#3b3a3a', 160, .008),
        curtain=fabric('curtain grey', '#686c6c', 200, .0006), curtain_b=fabric('curtain blue', '#76858a', 200, .0006), curtain_g=fabric('curtain taupe', '#7f7a71', 200, .0006), leather=fabric('leather brown', '#4b2a1e', 30, .003, '#5b3526', rough=.38), leather_t=fabric('leather tan', '#835735', 40, .002, '#94653e', rough=.45), sofa_l=fabric('leather sofa', '#55321e', 9, .012, '#6e4528', rough=.34), rosewood=pic('rosewood', 1.1, .56, .25), ribs=pic('ribs', .60, 2.2, .5),
        blackm=paint('r black plastic', '#0f1012', .3), blackg=paint('r black glass', '#07080a', .06), steel=paint('r steel', '#8f9092', .3, 1), brass=paint('r brass', '#9a8455', .3, 1), glaze=paint('r ceramic black', '#0d0d0f', .15), ceramic=paint('r ceramic white', '#efefec', .15), mirror=paint('r mirror', '#dfe4e6', .03, 1), wine=M('wine'), glass=M('glass'), cut=M('cut'), teal=paint('r teal box', '#5d7f8a', .45), terra=paint('r ribbed front', '#a8694e', .55), frost=paint('r frosted', '#cfd6d4', .3, alpha=.55), skirt=paint('r skirting slate', '#3b3d3e', .5), skirt_g=paint('r skirting olive', '#5d5440', .5), navyblue=paint('r kettle', '#1f2b57', .3), clay=paint('r clay', '#7c3f22', .5), leaf=paint('r leaf', '#6f9a35', .7), paper=paint('r paper', '#e9e4da', .8), counter=paint('r granite', '#17181a', .2), lattice=lattice(), bulb=paint('r lamp off', '#f2e6cf', .4), slat=pic('slats', 2.2, .56, .3), plinth=pic('plinth', 2.2, .56, .35))
    return m
def fabric(name, rgb, scale, bump, rgb2=None, rough=.9):
    n_ = 'r ' + name; m = bpy.data.materials.get(n_)
    if m: return m
    m = bpy.data.materials.new(n_); m.use_nodes = True; n = m.node_tree.nodes; L = m.node_tree.links; b = n['Principled BSDF']; b.inputs['Roughness'].default_value = rough; u = n.new('ShaderNodeUVMap'); u.uv_map = 'm'; t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = scale; t.inputs['Detail'].default_value = 4; L.new(u.outputs[0], t.inputs['Vector'])
    r = n.new('ShaderNodeMix'); r.data_type = 'RGBA'; c1, c2 = lin(rgb), lin(rgb2 or rgb); k = 1 if rgb2 else .93; r.inputs[6].default_value = [c1[0] * k, c1[1] * k, c1[2] * k, 1]; r.inputs[7].default_value = c2; L.new(t.outputs[0], r.inputs[0]); L.new(r.outputs[2], b.inputs['Base Color']); K._bump(m, n, b, t.outputs[0], bump)
    return m
def lattice():
    m = bpy.data.materials.get('r lattice')
    if m: return m
    m = bpy.data.materials.new('r lattice'); m.use_nodes = True; n = m.node_tree.nodes; L = m.node_tree.links; b = n['Principled BSDF']; b.inputs['Base Color'].default_value = lin('#141517'); b.inputs['Roughness'].default_value = .4; u = n.new('ShaderNodeUVMap'); u.uv_map = 'm'; k = n.new('ShaderNodeMapping'); k.inputs['Scale'].default_value = (1 / .46, 1 / .46, 1); t = n.new('ShaderNodeTexImage'); t.image = K._image('tex/r_lattice.webp'); L.new(u.outputs[0], k.inputs[0]); L.new(k.outputs[0], t.inputs[0]); L.new(t.outputs['Alpha'], b.inputs['Alpha']); return m
Q = {}                                              # filled by build(): the materials
# ================================================================ modelling kit: pieces are made in their own metres and then put in their place
class At:
    """a place: plan x, y, level z, turned by degrees (0: local x = east, y = north)"""
    def __init__(s, x, y, z, turn=0.):
        o = wf(x, y); e = np.subtract(wf(x + .3, y), wf(x - .3, y)); n = np.subtract(wf(x, y + .3), wf(x, y - .3)); a = (math.atan2(e[1], e[0]) + math.atan2(-n[0], n[1])) / 2 + math.radians(turn); s.o = np.array([o[0], o[1], z]); s.R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1.]])
    def __call__(s, V): return np.atleast_2d(np.asarray(V, float)) @ s.R.T + s.o
def rot(axis, deg, o=(0, 0, 0)):
    """turning about a local axis through o, for leaning parts"""
    a = math.radians(deg); c, s = math.cos(a), math.sin(a); R = dict(x=[[1, 0, 0], [0, c, -s], [0, s, c]], y=[[c, 0, s], [0, 1, 0], [-s, 0, c]], z=[[c, -s, 0], [s, c, 0], [0, 0, 1]])[axis]; R = np.array(R, float); o = np.array(o, float); return lambda V: (np.asarray(V, float) - o) @ R.T + o
class Piece:
    def __init__(s, name, c, x, y, z, turn=0.): s.name, s.c, s.at, s.g, s.r, s.T = name, c, At(x, y, z, turn), {}, random.Random(name + str(round(x * 100))), None
    def add(s, V, F, mat, grain=(1, 0, 0), smooth=False, uv=None, T=None):
        V = np.asarray(V, float); g = np.asarray(grain, float); off = (s.r.uniform(0, 3), s.r.uniform(0, 3)); U = []
        if uv is None:
            for f in F:
                p = V[list(f)]; n = np.cross(p[1] - p[0], p[2] - p[0]) if len(f) == 3 else np.cross(p[2] - p[0], p[3] - p[1]); l = np.linalg.norm(n); n = n / l if l > 1e-12 else np.array([0, 0, 1.]); u = g - n * (g @ n)
                if np.linalg.norm(u) < .4: h = np.array([-n[1], n[0], 0.]) if abs(n[2]) < .7 else np.array([1., 0, 0]) if abs(n[0]) < .6 else np.array([0, 1., 0]); u = h - n * (h @ n)
                u /= np.linalg.norm(u); v = np.cross(n, u); U += [(q @ u + off[0], q @ v + off[1]) for q in p]
        else: U = [uv[i] for f in F for i in f]
        if T: V = T(V)
        if s.T: V = s.T(V)
        k = s.g.setdefault((mat.name, smooth), [mat, [], [], [], 0]); k[1].append(s.at(V)); k[2] += [tuple(k[4] + i for i in f) for f in F]; k[3] += U; k[4] += len(V)
    def box(s, x0, x1, y0, y1, z0, z1, mat, b=.006, grain=None, T=None):
        """box with a small chamfer"""
        h = np.array([x1 - x0, y1 - y0, z1 - z0]) / 2; c = np.array([x0 + x1, y0 + y1, z0 + z1]) / 2; b = min(b, h.min() * .45); g = grain or [(1, 0, 0), (0, 1, 0), (0, 0, 1)][int(h.argmax())]
        V, idx = [], {}
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    for k in range(3): q = np.array([sx, sy, sz]) * h; d = np.array([b, b, b]); d[k] = 0; idx[sx, sy, sz, k] = len(V); V.append(c + q - np.array([sx, sy, sz]) * d)
        F = []
        for k in range(3):
            a, e = [(1, 2), (2, 0), (0, 1)][k]
            for sg in (-1, 1):
                r = []
                for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1)): t = [0, 0, 0]; t[k] = sg; t[a] = u; t[e] = v; r.append(idx[(*t, k)])
                F.append(tuple(r if sg > 0 else r[::-1]))
        if b > .0005:
            for k in range(3):
                a, e = [(1, 2), (2, 0), (0, 1)][k]
                for u in (-1, 1):
                    for v in (-1, 1):
                        t = lambda w: tuple({k: w, a: u, e: v}[i] for i in range(3)); q = [idx[(*t(-1), a)], idx[(*t(1), a)], idx[(*t(1), e)], idx[(*t(-1), e)]]; F.append(tuple(q if u * v < 0 else q[::-1]))
            for sx in (-1, 1):
                for sy in (-1, 1):
                    for sz in (-1, 1): q = [idx[sx, sy, sz, 0], idx[sx, sy, sz, 1], idx[sx, sy, sz, 2]]; F.append(tuple(q if sx * sy * sz > 0 else q[::-1]))
        s.add(V, F, mat, g, T=T)
    def bar(s, p, q, w, h, mat, b=.004, up=(0, 0, 1)):
        """square bar from p to q, w wide (level) and h high"""
        p, q = np.array(p, float), np.array(q, float); L = np.linalg.norm(q - p); d = (q - p) / L; up = np.array(up, float); x = np.cross(d, up); x = np.array([1., 0, 0]) if np.linalg.norm(x) < .05 else x / np.linalg.norm(x); y = np.cross(x, d); R = np.stack([d, x, y], 1); s.box(0, L, -w / 2, w / 2, -h / 2, h / 2, mat, b, (1, 0, 0), T=lambda V: V @ R.T + p)
    def cyl(s, p, q, r0, r1, mat, n=12, smooth=True):
        p, q = np.array(p, float), np.array(q, float); d = q - p; d /= np.linalg.norm(d); x = np.cross(d, [0, 0, 1.]); x = np.array([1., 0, 0]) if np.linalg.norm(x) < .02 else x / np.linalg.norm(x); y = np.cross(x, d); a = np.arange(n) * 2 * math.pi / n; ring = np.outer(np.cos(a), x) + np.outer(np.sin(a), y)
        V = np.concatenate([p + ring * r0, q + ring * r1]); s.add(V, [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], mat, d, smooth); s.add(V[:n], [tuple(range(n))], mat); s.add(V[n:], [tuple(range(n - 1, -1, -1))], mat)
    def sweep(s, P, r, mat, n=10, m=5, flat=1.):
        """smooth tube through points P with radii r; flat = height / width of the section"""
        P = np.array(P, float); r = np.array(r, float); k = len(P); t = np.linspace(0, k - 1, (k - 1) * m + 1); i = np.clip(t.astype(int), 0, k - 2); f = (t - i)[:, None]; g = lambda j: P[np.clip(i + j, 0, k - 1)]; C = .5 * (2 * g(0) + (g(1) - g(-1)) * f + (2 * g(-1) - 5 * g(0) + 4 * g(1) - g(2)) * f ** 2 + (3 * g(0) - g(-1) - 3 * g(1) + g(2)) * f ** 3); R = np.interp(t, np.arange(k), r); d = np.gradient(C, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); V = []; x = None
        for c, e, q in zip(C, d, R):
            x = np.cross(e, [0, 0, 1.]) if x is None else x - e * (x @ e); x = np.array([1., 0, 0]) if np.linalg.norm(x) < .02 else x / np.linalg.norm(x); y = np.cross(x, e); V += [c + q * (math.cos(a) * x + flat * math.sin(a) * y) for a in np.arange(n) * 2 * math.pi / n]
        L = len(C); s.add(V, [(j * n + a, j * n + (a + 1) % n, (j + 1) * n + (a + 1) % n, (j + 1) * n + a) for j in range(L - 1) for a in range(n)] + [tuple(range(n - 1, -1, -1)), tuple(range((L - 1) * n, L * n))], mat, (1, 0, 0), True)
    def lathe(s, prof, mat, n=24, c=(0, 0), sx=1., sy=1., T=None):
        """turned or oval body: profile [(radius, z)]"""
        a = np.arange(n) * 2 * math.pi / n; V = [(c[0] + r * sx * math.cos(t), c[1] + r * sy * math.sin(t), z) for r, z in prof for t in a]; F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)]; s.add(V, F, mat, (1, 0, 0), True, T=T)
    def soft(s, cx, cy, cz, w, d, h, r, mat, crown=0., wave=0., n=None, T=None, dip=(), side=.6):
        """cushion, mattress: box with round edges; crown = how much the top swells; wave = small folds; dip = [(x, y, radius, depth)] buttons"""
        H = np.array([w, d, h]) / 2; r = min(r, *(H * .98)); n = n or [max(4, min(40, int(v / .055))) for v in (w, d, h)]; V, F = [], []; ph = [s.r.uniform(0, 6) for _ in range(8)]
        for k in range(3):
            a, e = [(1, 2), (2, 0), (0, 1)][k]; na, ne = n[a], n[e]
            for sg in (-1, 1):
                i0 = len(V); g = lambda m: np.sin(np.linspace(-1, 1, m + 1) * math.pi / 2)          # denser towards the edges
                for v in g(ne):
                    for u in g(na): t = np.zeros(3); t[k] = sg; t[a] = u; t[e] = v; V.append(t * H)
                for j in range(ne):
                    for i in range(na): q = (i0 + j * (na + 1) + i, i0 + j * (na + 1) + i + 1, i0 + (j + 1) * (na + 1) + i + 1, i0 + (j + 1) * (na + 1) + i); F.append(q if sg > 0 else q[::-1])
        V = np.array(V); I = np.clip(V, -(H - r), H - r); D = V - I; l = np.linalg.norm(D, axis=1, keepdims=True); V = I + np.where(l > 1e-9, D / np.maximum(l, 1e-9) * r, 0); up = np.clip(V[:, 2] / H[2], 0, 1)
        V[:, 2] += up * crown * (1 - np.clip(abs(V[:, 0]) / H[0], 0, 1) ** 2.5) * (1 - np.clip(abs(V[:, 1]) / H[1], 0, 1) ** 2.5)
        if wave: V[:, 2] += up * wave * (np.sin(V[:, 0] * 9 + 3 * np.sin(V[:, 1] * 5 + ph[0]) + ph[1]) + np.sin(V[:, 1] * 11 + 2 * np.sin(V[:, 0] * 7 + ph[2]) + ph[3])) / 2; V[:, :2] += (wave * side * np.sin(V[:, 2:3] * 25 + V[:, 1::-1] * 13 + ph[4]))
        for x, y, q, dz in dip: V[:, 2] -= up * dz * np.exp(-((V[:, 0] - x) ** 2 + (V[:, 1] - y) ** 2) / q ** 2)
        V += [cx, cy, cz]; s.add(V, F, mat, (1, 0, 0), True, T=T)
    def pillow(s, w, d, h, mat, T, wave=.006):
        m = 18; V, F = [], []; g = np.sin(np.linspace(-1, 1, m + 1) * math.pi / 2); ph = [s.r.uniform(0, 6) for _ in range(4)]
        for sg in (1, -1):
            k = len(V)
            for v in g:
                for u in g: t = (max(0, 1 - abs(u) ** 3.2) * max(0, 1 - abs(v) ** 3.2)) ** .5; V.append((w / 2 * u * (1 - .05 * (1 - v * v)), d / 2 * v * (1 - .07 * (1 - u * u)), sg * h / 2 * t + wave * t * math.sin(6 * u + 4 * v * math.cos(3 * u + ph[0]) + ph[1])))
            for j in range(m):
                for i in range(m): q = (k + j * (m + 1) + i, k + j * (m + 1) + i + 1, k + (j + 1) * (m + 1) + i + 1, k + (j + 1) * (m + 1) + i); F.append(q if sg > 0 else q[::-1])
        s.add(V, F, mat, (1, 0, 0), True, T=T)
    def done(s):
        for (n, smooth), (mat, V, F, U, _) in s.g.items():
            m = bpy.data.meshes.new(s.name); V = np.concatenate(V); m.from_pydata(V.tolist(), [], F); m.materials.append(mat); l = m.uv_layers.new(name='m'); l.data.foreach_set('uv', np.array(U, np.float32).ravel())
            if smooth: m.polygons.foreach_set('use_smooth', [True] * len(F))
            m.update(); o = bpy.data.objects.new(s.name, m); col(s.c).objects.link(o)
        return s
def block(name, x0, x1, y0, y1, z0, z1, c, m=None, top=None, uvo=(0, 0), **side):
    """wall piece or floor in plan numbers (follows the true walls); m = material, or one per side: S= E= N= W=, top="""
    v = [(*wf(x, y), z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]; F = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]; me = bpy.data.meshes.new(name); me.from_pydata(v, [], F); P = [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]; l = me.uv_layers.new(name='m'); ms = [m or side.get('S'), top or m, side.get('S', m), side.get('E', m), side.get('N', m), side.get('W', m)]; names = []
    for p, k in zip(me.polygons, ms):
        k = k or Q['white']
        if k.name not in names: names.append(k.name); me.materials.append(k)
        p.material_index = names.index(k.name); ax = [(0, 1), (0, 1), (0, 2), (1, 2), (0, 2), (1, 2)][p.index]
        for i in p.loop_indices: q = P[me.loops[i].vertex_index]; l.data[i].uv = (q[ax[0]] + uvo[0], q[ax[1]] + uvo[1])
    o = bpy.data.objects.new(name, me); col(c).objects.link(o); return o
def iwall(name, x0, x1, y0, y1, c, holes=(), z0=None, z1=None, cut=True, **side):
    """inner wall with door holes [(from, to, bottom, top)] along its length; cut walls get the red cut face"""
    z0 = (FL if c == F1 else GF) if z0 is None else z0; z1 = (CUT1 if c == F1 else CUT0) + .004 + .004 * (len([o for o in col(c).objects if o.name.startswith('wall')]) % 3) if z1 is None else z1; alongx = x1 - x0 > y1 - y0; a0, a1 = (x0, x1) if alongx else (y0, y1); s = a0; top = Q['cut'] if cut else Q['white']
    def pc(a, b, lo, hi):
        if b - a > .004 and hi - lo > .004: block(name, *((a, b, y0, y1) if alongx else (x0, x1, a, b)), lo, hi, c, top=top if hi >= z1 - .0001 else Q['white'], **side)
    for h in sorted(holes): pc(s, h[0], z0, z1); pc(h[0], h[1], z0, min(h[2], z1)); pc(h[0], h[1], min(h[3], z1), z1); s = h[1]
    pc(s, a1, z0, z1)
def frame(name, x0, x1, y0, y1, z0, z1, c, mat=None, w=.06, cut=True):
    """door frame in a wall hole (seen as two posts when cut)"""
    mat = mat or Q['wine']; top = (CUT1 if c == F1 else CUT0) if cut else z1; alongx = x1 - x0 > y1 - y0; t = Q['cut'] if cut else mat
    for a in (0, 1):
        if alongx: x = x0 if a == 0 else x1 - w; block(name, x, x + w, y0 - .012, y1 + .012, z0, min(top, z1), c, mat, top=t)
        else: y = y0 if a == 0 else y1 - w; block(name, x0 - .012, x1 + .012, y, y + w, z0, min(top, z1), c, mat, top=t)
    if not cut: block(name, x0, x1, y0 - .012, y1 + .012, z1 - w, z1, c, mat) if alongx else block(name, x0 - .012, x1 + .012, y0, y1, z1 - w, z1, c, mat)
def leaf(name, c, x, y, z, turn, w, h, mat, louvre=True, t=.04):
    """door leaf: hinge at x, y, lying along local +x"""
    p = Piece(name, c, x, y, z, turn); top = min(h, 1.05); p.box(0, w, -t / 2, t / 2, .01, top, mat, .003, (0, 0, 1))
    if louvre:
        for i in range(int(top / .062)): z_ = .06 + .062 * i; p.box(.09, w - .09, -t / 2 - .006, t / 2 + .006, z_, z_ + .045, mat, .004)
    p.cyl((w - .06, -t / 2 - .05, .98), (w - .06, t / 2 + .05, .98), .012, .012, Q['steel']); p.box(.0, w, -t / 2, t / 2, top - .002, top, Q['cut'] if h > 1.05 else mat, 0); p.done()
def skirt(x0, x1, y0, y1, z, c, m, h=.10): block('skirting', x0, x1, y0, y1, z, z + h, c, m)
# ================================================================ first floor: floors, walls, windows, doors
def curt(c, side, v0, v1, z0, z1, mat, off=.30, fold=.085, deep=.05, seed=0, flare=.0):
    """hanging curtain in front of an outer wall, folds of uneven width, looser at the foot. side S/N along x, W/E along y (plan numbers, v0 < v1); off = distance from the outer face"""
    face = dict(S=-3.95 if c == F1 else -4.17, N=5.20, W=-7.13, E=7.38)[side]; f = (lambda v: np.array(wf(v, face))) if side in 'SN' else (lambda v: np.array(wf(face, v))); a, b = f(v0), f(v1); L = float(np.linalg.norm(b - a)); d = (b - a) / L; n = np.array([-d[1], d[0]]) * (1 if side in 'SE' else -1); r = np.random.default_rng(seed or 1 + int(abs(v0 * 37 + v1 * 11) * 10)); k = max(3, round(L / fold)); w = r.uniform(.65, 1.4, k); w *= L / w.sum(); am = r.uniform(.6, 1.15, k) * deep; lean = r.uniform(-.25, .25, k); u = np.linspace(0, 1, 9)[:-1]; S_, O_ = [], []; x = 0
    for i in range(k): S_ += list(x + w[i] * (u + lean[i] * np.sin(math.pi * u) * .3)); O_ += list(am[i] * np.sin(math.pi * u) ** .75); x += w[i]
    S_, O_ = np.array(S_ + [L]), np.array(O_ + [0]); V = []; hs = (0, .12, .35, .65, .92, 1.)
    for h in hs: g = 1 - .45 * h; t = (S_ - L / 2) * (1 + flare * (1 - h) ** 2) + L / 2 + .012 * np.sin(S_ * 23 + h * 5) * (1 - h); [V.append((*(a + d * q_ + n * (off + o * g)), z0 + (z1 - z0) * h)) for q_, o in zip(t, O_)]
    m = len(S_); F = [(j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i) for j in range(len(hs) - 1) for i in range(m - 1)]; return mesh('curtain', V, F, mat, c, smooth=True)
def first_shell(c=F1):
    q = Q; W = q['white']; B = q['blue_wall']; S = q['slate']; t = 'floor'
    block('slab first', -7.12, 7.37, -3.94, 5.19, -1.40, FL - .02, c, W)
    for n, x0, x1, y0, y1, m in (('bed2', -6.98, -2.43, -3.86, .34, S), ('living', -2.43, 2.37, -3.86, 5.19, q['planks']), ('bed1', 2.37, 7.22, -3.86, .62, S), ('bath2', -6.98, -4.56, .34, 1.98, q['btile']), ('bathb', -4.56, -2.43, .34, 2.12, S), ('bunk', -6.98, -2.43, 2.12, 5.1, S), ('bath1', 5.50, 7.22, .62, 3.44, q['rtile']), ('kitchen', 2.37, 7.22, 3.44, 5.19, q['wtile']), ('kitchen b', 2.37, 5.50, .62, 3.44, q['wtile'])): block('floor ' + n, x0, x1, y0, y1, FL - .02, FL, c, m, uvo=(4.08, 3.62) if n == 'bed2' else (0, 0))
    block('bunk threshold', -4.56, -2.43, 1.98, 2.12, FL - .02, FL + .001, c, S); block('bath2 floor W', -6.98, -4.56, 1.98, 2.12, FL - .02, FL, c, S)
    T.outer_walls1(c, cut=CUT1, sides='SW', curtains=False); T.outer_walls1(c, cut=None, sides='E', curtains=False); T.balcony(c)
    for o in [o for o in col(c).objects if o.name.startswith(('bath window', 'window W bath', 'window W bunkN', 'window W bunkS'))]: bpy.data.objects.remove(o)        # these windows begin above the cut
    block('corner cap', -7.15, -6.88, -3.97, -3.70, CUT1 - .03, CUT1 + .018, c, q['cut']); block('corner cap', 7.13, 7.40, 4.95, 5.22, TOP1 - .03, TOP1 + .006, c, W); block('corner cap', -7.15, -6.88, 4.95, 5.22, TOP1 - .03, TOP1 + .006, c, W)
    for x, x0, x1 in ((-2.468, -2.60, -2.06), (2.09, 1.95, 2.56)):       # tops of the two white fins and of the walls behind them
        h = T.at(*T._side(T.C1, 'S'), T.along(T.C1, 'S', x)); T.obox('fin cap', (h[0] - .12, -5.092 - .0156 * x), (h[0] + .12, -5.092 - .0156 * x), 0, 1.24, CUT1 - .02, CUT1 + .016, q['cut'], c); block('corner cap', x0, x1, -3.96, -3.69, CUT1 - .03, CUT1 + .020, c, q['cut'])
    # back wall, full height, with the bunk window, the open entrance door, the glazed unit and the kitchen's back door
    bw = (-6.65, -2.62, .07, 1.44); ed = (-1.83, -.65, FL, 1.26); gu = (-.40, 1.87, FL, 1.24); kd = (2.55, 3.40, FL, 1.0)
    iwall('back wall bunk', -7.13, -2.31, YN, 5.20, c, [bw], z1=TOP1, cut=False, S=W, N=W); iwall('back wall living', -2.31, 2.25, YN, 5.20, c, [ed, gu], z1=TOP1, cut=False, S=B, N=W); iwall('back wall kitchen', 2.25, 7.38, YN, 5.20, c, [kd], z1=TOP1, cut=False, S=W, N=W)
    w = lambda n, h, bars, lev, **k: window(n, wf(h[1], 5.20), wf(h[0], 5.20), h[2], h[3], bars, lev, c, **k)
    w('bunk window', bw, [(.80, .06), (1.60, .06), (2.43, .06), (3.23, .06)], []); w('glazed unit', gu, [(gu[1] - 1.34, .08), (gu[1] - .08, .08)], [.73], inset=.08, edge=.08, glass=False); g = lambda x0, x1, z0, z1, m: block('pane', x0, x1, 5.10, 5.106, z0, z1, c, m)
    for x0, x1 in ((-.32, .04), (.12, 1.30), (1.38, 1.79)): g(x0, x1, .76, 1.16, q['glass']); g(x0, x1, FL + .08, .44, q['frost']); g(x0, x1, .44, .70, q['glass'])
    for x0, x1 in ((-.32, .04), (1.38, 1.79)): block('glazed unit rail', x0, x1, 5.06, 5.13, -.56, -.49, c, q['wine'])
    frame('entrance frame', ed[0], ed[1], YN + .04, 5.20, FL, ed[3], c, cut=False, w=.07); frame('kitchen door frame', kd[0], kd[1], YN + .06, 5.19, FL, kd[3], c, cut=False); block('kitchen door', kd[0] + .06, kd[1] - .06, 5.08, 5.12, FL, kd[3] - .06, c, q['mahog'])
    p = Piece('entrance door', c, -1.80, 4.95, FL, -97); p.box(0, 1.04, -.02, .02, .01, 2.18, q['teak_d'], .003, (1, 0, 0)); p.box(.80, .90, -.026, .026, .12, 2.06, q['blackg'], .002); [p.box(0, 1.04, -.0215, .0215, .2 * i, .2 * i + .008, q['walnut'], 0) for i in range(1, 11)]; p.cyl((.97, -.07, 1.0), (.97, .07, 1.0), .016, .016, q['brass']); p.done()
    # inner walls
    d2, db, d1 = (-3.66, -2.76, FL, 1.0), (2.26, 3.14, FL, 1.0), (-3.66, -2.66, FL, 1.0)
    for y0, y1, m, h in ((-3.72, .27, W, [d2]), (.27, 2.05, q['grey'], []), (2.05, YN, W, [db])): iwall('wall bed2 living', -2.43, -2.19, y0, y1, c, h, W=m, E=B)
    iwall('wall living bed1', 2.13, 2.37, -3.72, YN, c, [d1, (.76, 1.50, FL, 1.3)], W=B, E=W)
    for a, b, f in ((-3.66, -2.76, (-2.43, -2.19)), (2.26, 3.14, (-2.43, -2.19)), (-3.66, -2.66, (2.13, 2.37))): frame('door frame', f[0], f[1], a, b, FL, 1.0, c)
    iwall('wall bed2 back', XW, -2.43, .20, .34, c, [(-5.22, -4.57, FL, .95)], S=W, N=q['black']); frame('door frame', -5.22, -4.57, .20, .34, FL, .95, c, q['red'], .05)
    iwall('wall baths', -4.57, -4.46, .34, 1.98, c, W=q['beige'], E=q['grey']); iwall('wall bath2 bunk', XW, -4.56, 1.98, 2.12, c, S=q['black'], N=W); iwall('wall bathb bunk', -4.56, -2.43, 1.98, 2.12, c, [(-4.45, -3.82, FL, .95)], S=q['grey'], N=W); frame('door frame', -4.45, -3.82, 1.98, 2.12, FL, .95, c, q['teak_d'], .05)
    iwall('wall bed1 back', 2.37, XE, .62, .76, c, [(5.68, 6.41, FL, .98)], S=W, N=q['grey']); frame('door frame', 5.68, 6.41, .62, .76, FL, .98, c, q['teak_d'], .05)
    iwall('wall bath1 west', 5.44, 5.56, .76, 3.44, c, W=W, E=q['grey']); iwall('wall bath1 back', 5.44, XE, 3.44, 3.56, c, S=q['green'], N=W); block('bath1 east tiles', XE - .012, XE, .76, 3.44, FL, 0.0, c, q['green'])
    block('niche back', 2.78, 2.90, .76, 1.62, FL, CUT1, c, W, top=q['cut'], W=q['beige']); block('niche side', 2.37, 2.78, 1.50, 1.62, FL, CUT1, c, W, top=q['cut'])
    # skirtings on the walls one sees
    k = q['skirt']; skirt(XW, -5.22, .188, .20, FL, c, k); skirt(-4.57, -2.43, .188, .20, FL, c, k); skirt(-2.442, -2.43, -2.76, .20, FL, c, k); skirt(2.37, 5.68, .608, .62, FL, c, k); skirt(6.41, XE, .608, .62, FL, c, k); skirt(XE - .012, XE, -3.72, .62, FL, c, k); skirt(XW, -2.43, YN - .012, YN, FL, c, k); skirt(-2.442, -2.43, 3.14, YN, FL, c, k)
    for a, b in ((-2.66, .76), (1.50, YN)): skirt(2.118, 2.13, a, b, FL, c, q['planks'])
    for a, b in ((-2.19, -1.83), (-.65, -.40), (1.87, 2.13)): skirt(a, b, YN - .012, YN, FL, c, q['planks'])
    for a, b in ((-2.66, 2.26), (3.14, YN)): block('ribbed panelling', -2.19, -2.165, a, b, FL + .10, CUT1, c, q['ribs'], top=q['cut']); skirt(-2.19, -2.178, a, b, FL, c, q['planks'])
    # door leaves as they stand on the photos
    leaf('door bed2', c, -2.45, -3.60, FL, 180, .86, 2.0, q['wine']); leaf('door bed1', c, 2.39, -3.60, FL, 0, .90, 2.0, q['wine']); leaf('door bunk', c, -2.45, 2.23, FL, 180, .82, 2.0, q['mahog']); leaf('door bath2', c, -5.17, .27, FL, 0, .55, 2.0, q['teak_d'], False); leaf('door bath1', c, 5.73, .69, FL, 0, .63, 2.0, q['teak'], False); leaf('door bathb', c, -4.42, 1.97, FL, -88, .62, 2.0, q['teak_d'], False)
    # curtains: drawn to the sides; south and west ones cut with their walls
    g, b = q['curtain'], q['curtain_b']
    for s, v0, v1, m in (('S', -6.72, -5.92, g), ('S', -3.50, -2.92, g), ('W', -3.62, -2.66, g), ('W', -1.24, -.34, g), ('S', 6.22, 6.92, g), ('S', 2.60, 3.14, g)): curt(c, s, v0, v1, FL + .02 if s == 'S' else FL + .14, CUT1, m, .33)
    curt(c, 'E', -3.66, -3.02, FL + .03, 1.56, g, .33); curt(c, 'E', -.42, .50, FL + .03, 1.56, g, .33)
    curt(c, 'N', -6.72, -4.42, .02, 1.50, b, .31, .115, .055, seed=5); curt(c, 'N', -4.50, -2.58, .02, 1.50, b, .32, .115, .055, seed=9)
    for v0, v1 in ((3.02, 3.27), (3.72, 3.93)): curt(c, 'W', v0, v1, FL + .62, CUT1, b, .30, .06, .04)
# ================================================================ ground floor: floors, walls, pit
def ground_shell(c=F0):
    q = Q; W = q['white']; G = q['grey_wall']; t = q['gtile']
    [block('ground slab', a, b, -4.17, .68, -4.72, -4.60, c, W) for a, b in ((-7.13, -2.31), (2.25, 7.38))]; block('pit slab', -2.31, 2.25, -2.95, .68, -5.10, -5.02, c, q['dark'])
    for n, x0, x1, y0, y1, z0, z1, m in (('bed3', -7.0, -2.31, -4.10, .60, -4.62, GF, t), ('bed4', 2.25, 7.25, -4.10, .60, -4.62, GF, t), ('sunken', -2.31, 2.25, -4.10, -2.90, -4.72, GF, t), ('threshold', -2.22, 2.04, -4.235, -4.05, -4.60, GF + .006, t), ('pit', -2.31, 2.25, -2.90, .60, -5.02, PIT, q['dark'])): block('floor ' + n, x0, x1, y0, y1, z0, z1, c, q['stone'] if m is t else m, top=m)
    T.outer_walls0(c, cut=CUT0, sides='SW', curtains=False); T.outer_walls0(c, cut=None, sides='E', curtains=False)
    for o in [o for o in col(c).objects if o.name.startswith(('window W bed3 level', 'window W bath3'))]: bpy.data.objects.remove(o)        # above the cut
    block('corner cap', -7.16, -6.86, -4.20, -3.90, CUT0 - .03, CUT0 + .018, c, q['cut']); block('corner cap', 7.10, 7.42, .43, .72, TOP0 - .03, TOP0 + .05, c, W)
    block('corner cap', -7.12, -6.86, -1.10, -.92, CUT0 - .03, CUT0 + .018, c, q['cut'])
    for a, b in ((-2.62, -2.06), (1.80, 2.56)): block('corner cap', a, b, -4.19, -3.88, CUT0 - .03, CUT0 + .020, c, q['cut'])
    for a, b, d0, d1 in ((-2.44, -2.18, -3.46, -2.59), (2.12, 2.38, -3.51, -2.65)): block('door threshold', a, b, d0, d1, GF - .1, GF + .008, c, t)
    # rim of the pit: front kerb, side and back benches, dark timber
    d = q['dark']; block('kerb', -1.72, 2.13, -2.92, -2.67, GF, RIM, c, d); block('kerb skirt', -2.19, 2.13, -2.67, -2.655, PIT, RIM, c, d); block('kerb low step', -2.19, -1.72, -2.92, -2.67, GF - .05, GF + .02, c, d); block('bench back', -2.19, 2.13, -.30, .45, PIT, RIM, c, d); block('bench east', 1.52, 2.13, -2.67, -.30, PIT, RIM, c, d); block('bench west', -2.19, -1.63, -2.45, -.30, PIT, RIM, c, d)
    # back wall full height with the copper panels; the light lines are white strips by day and glow with lit_sunken
    iwall('back wall', -7.13, 7.38, .45, .68, c, z1=TOP0, cut=False, z0=PIT, S=W, N=W); block('back wall lounge', -2.19, 2.13, .438, .45, RIM, TOP0, c, G)
    x0, z0, w, h = -1.83 - .06, RIM - .0, 3.78, 2.76; me = mesh('copper wall', [(*wf(x0, .425), z0), (*wf(x0 + w, .425), z0), (*wf(x0 + w, .425), z0 + h), (*wf(x0, .425), z0 + h)], [(0, 1, 2, 3)], copper(), c); uv = me.data.uv_layers['m']; [setattr(uv.data[i], 'uv', p) for i, p in enumerate(((0, .018), (1, .018), (1, 1), (0, 1)))]
    # inner walls
    for side, x0, x1, dr in ((-1, -2.43, -2.19, (-3.45, -2.60, GF, -2.5)), (1, 2.13, 2.37, (-3.50, -2.66, GF, -2.5))): iwall('wall lounge', x0, x1, -3.92, .45, c, [dr], W=W if side < 0 else G, E=G if side < 0 else W); frame('door frame', x0, x1, dr[0], dr[1], GF, -2.5, c)
    for s in (-1, 1):
        X = lambda a, b: (min(s * a, s * b), max(s * a, s * b)); a = X(4.16, 7.05 if s > 0 else 6.95); f = lambda a, b, y0, y1, z0, z1, n, **k: iwall(n, *X(a, b), y0, y1, c, z0=z0, z1=z1, **k)
        px = (4.10, 6.06) if s > 0 else (4.12, 6.06); f(4.16, px[1], -1.08, -.94, GF, TOP0, 'wall headboard', cut=False, S=W, N=q['ochre']); f(px[1], 7.05, -1.08, -.94, GF, CUT0, 'wall headboard', S=W, N=q['ochre'])
        f(4.20, 4.32, -.94, .45, GF, CUT0, 'wall bath door side', holes=[(-.85, -.10, GF, -2.6)], W=q['ochre'] if s < 0 else W, E=W if s < 0 else q['ochre']); frame('door frame', *X(4.20, 4.32), -.85, -.10, GF, -2.6, c, q['teak_d'], .05)
        f(2.37, 3.18, -1.08, -.96, GF, CUT0, 'wall stub', S=W, N=W, W=W, E=W); block('bath tiles', *X(4.32, 6.95), .438, .45, GF, -2.2, c, q['ochre']); block('bath floor', *X(4.26, 6.97), -.94, .45, GF - .01, GF + .002, c, q['gtile'])
        # timber platform along the windows
        p = q['planks_g']; x = X(4.22, 7.0); block('platform', *x, -4.05, -1.08, GF, GP, c, q['plinth'], top=p); block('stone under window', *((XW, XW + .03) if s < 0 else (XE - .03, XE)), -3.80 if s < 0 else -3.72, -1.08, GP, -4.02 if s < 0 else -3.95, c, q['stone'], top=W)
        k = q['skirt_g']; skirt(*X(2.37, 3.18), -1.092, -1.08, GF, c, k); skirt(*X(2.37, 4.2), .438, .45, GF, c, k)
        if s < 0: skirt(-2.442, -2.43, -2.60, -1.08, GF, c, k)
        else: skirt(XE - .04, XE - .03, -3.92, -3.72, GP, c, q['planks_g'], .09)
        leaf('door bath', c, s * 4.26, -.15 if s > 0 else -.80, GF, -90 if s > 0 else 90, .62, 2.0, q['teak_d'], False)
    leaf('door bed4', c, 2.40, -3.46, GF, -12, .80, 2.0, q['mahog']); leaf('door bed3', c, -2.17, -3.42, GF, -62, .80, 2.0, q['mahog'])
    g = q['curtain_g']
    for s, v0, v1 in (('S', -6.78, -6.22), ('S', -3.30, -2.66), ('W', -3.62, -2.68), ('W', -1.84, -1.18), ('S', 2.62, 3.22), ('S', 5.80, 6.52)): curt(c, s, v0, v1, GP + .02 if s == 'S' and abs(v0) > 4 else GF + .05 if s == 'S' else -4.06, CUT0, g, .34)
    curt(c, 'E', -3.72, -3.22, -3.98, -1.66, g, .36); curt(c, 'E', -1.76, -1.18, -3.98, -1.66, g, .36)
def copper(glow=.45):
    """the glowing copper wall: the real one, straightened from photo 06491; it gives a little light of its own even by day"""
    m = bpy.data.materials.get('r copper wall')
    if m: return m
    m = bpy.data.materials.new('r copper wall'); m.use_nodes = True; n = m.node_tree.nodes; L = m.node_tree.links; b = n['Principled BSDF']; t = n.new('ShaderNodeTexImage'); t.image = K._image('tex/r_copper.webp'); t.extension = 'EXTEND'; u = n.new('ShaderNodeUVMap'); u.uv_map = 'm'; L.new(u.outputs[0], t.inputs[0]); L.new(t.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .35; b.inputs['Metallic'].default_value = .2; L.new(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = glow; return m
# ================================================================ furniture (local metres: x = along, front towards -y, back at +y)
def bed(c, x, y, z, w=1.83, l=2.0, turn=0, kind='platform', duvet=None, seed=0, head='head', hw=1.81, flat=False, hx=0.):
    """x, y = middle of the head end at the wall. kind platform: overhanging board on a set-back plinth; box: plinth boards down to the tiles on one side"""
    q = Q; p = Piece(f'bed {seed}', c, x, y, z, turn); L = -l; lin_ = q['linen']
    if kind == 'platform':
        p.box(-w / 2 + .11, w / 2 - .11, L + .25, -.10, 0, .21, q['teak']); p.box(-w / 2, w / 2, L, -.06, .205, .305, q['teak_d'], .008); mt, mh, mw, ml = .30, .21, w - .05, l - .10
    else: p.box(-w / 2, w / 2, L, -.06, -.19, .165, q['plinth'], .008); mt, mh, mw, ml = .165, .19, w - .03, l - .09
    top = mt + mh; p.soft(0, L / 2 - .02, mt + mh / 2, mw, ml, mh, .065, lin_, .012, .004, n=[22, 24, 6])
    hz0 = top - .10; hz1 = hz0 + .58; p.box(hx - hw / 2, hx + hw / 2, -.085, -.01, hz0, hz1, q[head], .012); u = hw / 2 - .012; p.add([(hx - u, -.0862, hz0 + .01), (hx + u, -.0862, hz0 + .01), (hx + u, -.0862, hz1 - .012), (hx - u, -.0862, hz1 - .012)], [(0, 1, 2, 3)], q[head], uv=[(.02, .0), (.02 + 2 * u, .0), (.02 + 2 * u, .57), (.02, .57)])
    for i, sx in enumerate((-.43, .43)):
        a = p.r.uniform(-5, 5)
        if flat: t1, t2, t3 = rot('x', 12 + 5 * i), rot('z', a), np.array([sx, -.36, top + .075]); p.pillow(.70, .46, .15, lin_, lambda V: t2(t1(V)) + t3)
        else: t1, t2, t3 = rot('x', 62 - 6 * i), rot('z', a), np.array([sx, -.225, top + .20]); p.pillow(.68, .46, .16, lin_, lambda V: t2(t1(V)) + t3)
    if duvet:    # quilt over the foot end, turned back once, hanging a hand's breadth over the sides
        d0, d1 = L + .02, L + duvet; D = q['duvet']; p.soft(0, (d0 + d1) / 2, top + .008, mw + .05, d1 - d0, .065, .030, D, .016, .010, n=[34, 26, 4], side=.15); p.soft(0, d1 - .10, top + .042, mw + .045, .24, .045, .022, D, .008, .008, n=[34, 8, 3], side=.2); p.soft(0, L + .035, top - .055, mw + .045, .05, .15, .024, D, 0, .005, n=[34, 3, 5], side=.3)
        for s_ in (-1, 1): p.soft(s_ * (mw / 2 + .004), (d0 + d1) / 2, top - .045, .045, d1 - d0 - .02, .13, .022, D, 0, .005, n=[3, 26, 5], side=.3)
    return p.done()
def swan(p, x, y, z, s=1):
    """towel rolled into a swan, tail towards the middle of the bed"""
    P = [(-.30, .02, .02), (-.20, .01, .035), (-.08, 0, .05), (.04, 0, .055), (.12, .01, .075), (.155, .01, .125), (.125, .01, .175), (.06, .01, .185), (.015, .01, .155), (.0, .01, .115)]; p.sweep([(x + s * a, y + b, z + c) for a, b, c in P], [.012, .034, .050, .056, .050, .042, .037, .034, .030, .018], Q['linen'], 10, 4, .9)
def glass_table(c, x, y, z, w, d, h, turn=0, mat='red', shrink=.60):
    """low table: glass in a dark frame on four legs that lean in to a small base frame"""
    q = Q; p = Piece('glass table', c, x, y, z, turn); m = q[mat]; t = .055
    for a, b in (((-w / 2, -d / 2), (w / 2, -d / 2)), ((-w / 2, d / 2), (w / 2, d / 2))): p.box(a[0], b[0], a[1] - t / 2 + (t / 2 if a[1] < 0 else -t / 2), a[1] + t / 2 + (t / 2 if a[1] < 0 else -t / 2), h - .045, h, m, .004)
    for s in (-1, 1): p.box(s * w / 2 - (t if s > 0 else 0), s * w / 2 + (t if s < 0 else 0), -d / 2 + t, d / 2 - t, h - .045, h, m, .004, (0, 1, 0))
    p.box(-w / 2 + t, w / 2 - t, -d / 2 + t, d / 2 - t, h - .014, h - .004, q['glass'], 0); W, D = w * shrink, d * .8
    for s in (-1, 1): p.bar((-W / 2, s * D / 2, .025), (W / 2, s * D / 2, .025), .05, .045, m); p.bar((s * W / 2, -D / 2, .025), (s * W / 2, D / 2, .025), .05, .045, m); [p.bar((s * W / 2, e * D / 2, .03), (s * (w / 2 - .03), e * (d / 2 - .03), h - .03), .05, .045, m) for e in (-1, 1)]
    return p.done()
def round_chair(c, x, y, z, turn):
    """bedroom one: round brown leather seat, bean-shaped back on two dark posts"""
    q = Q; p = Piece('leather chair', c, x, y, z, turn); l = q['leather']; w = q['walnut']; p.lathe([(.01, .30), (.24, .30), (.285, .32), (.292, .40), (.28, .455), (.235, .478), (.12, .488), (.002, .49)], l, 28)
    for sx, sy in ((-1, -1), (1, -1)): p.cyl((sx * .17, sy * .17, .31), (sx * .225, sy * .225, 0), .024, .015, w, 8)
    for sx in (-1, 1): p.bar((sx * .17, .30, 0), (sx * .165, .235, .40), .036, .045, w); p.bar((sx * .165, .235, .38), (sx * .15, .31, .66), .034, .04, w)
    def bend(V): V = np.array(V); R = .42; a = V[:, 0] / R; r = R + V[:, 1]; y_ = .36 - R + r * np.cos(a); V2 = np.stack([r * np.sin(a), y_, V[:, 2]], 1); return rot('x', -10, (0, .33, .55))(V2)
    V0 = len(p.g); p.soft(0, 0, .70, .52, .065, .27, .032, l, 0, 0, n=[20, 3, 10], T=lambda V: bend(np.stack([V[:, 0] * (1 - .25 * ((V[:, 2] - .70) / .135) ** 2 * (V[:, 2] < .70)), V[:, 1], V[:, 2] - .035 * np.clip(abs(V[:, 0]) / .26, 0, 1) ** 3 * np.sign(V[:, 2] - .70)], 1))); return p.done()
def slipper_chair(c, x, y, z, turn):
    """bedroom two: armless chair in blue-green paisley"""
    q = Q; p = Piece('paisley chair', c, x, y, z, turn); f = q['pattern']; w = q['walnut']; p.soft(0, 0, .345, .60, .62, .21, .06, f, .035, 0, n=[14, 14, 6]); p.soft(0, .285, .70, .55, .10, .33, .035, f, 0, 0, n=[12, 4, 9], T=rot('x', -12, (0, .28, .5)))
    for sx in (-1, 1): p.cyl((sx * .24, -.25, .26), (sx * .245, -.265, 0), .026, .016, w, 8); p.bar((sx * .22, .32, 0), (sx * .21, .25, .28), .04, .045, w); p.bar((sx * .19, .27, .40), (sx * .19, .30, .60), .035, .04, w)
    return p.done()
def pouf(c, x, y, z):
    q = Q; p = Piece('paisley stool', c, x, y, z, 20); p.lathe([(.01, .22), (.17, .22), (.19, .235), (.195, .33), (.185, .40), (.15, .425), (.002, .435)], q['pattern'], 26)
    for a in (45, 135, 225, 315): u, v = math.cos(math.radians(a)), math.sin(math.radians(a)); p.cyl((.12 * u, .12 * v, .23), (.15 * u, .15 * v, 0), .02, .013, q['walnut'], 8)
    return p.done()
def lattice_chair(c, x, y, z, turn):
    """black plastic chair with the web of holes"""
    q = Q; p = Piece('lattice chair', c, x, y, z, turn); l, b = q['lattice'], q['blackm']; m = 10; V, F, U = [], [], []
    prof = [(-.22, .425), (-.17, .445), (-.05, .435), (.08, .430), (.165, .445), (.20, .50), (.215, .60), (.235, .70), (.262, .80), (.275, .845)]; n = len(prof); ln = np.concatenate([[0], np.cumsum([math.dist(a, b_) for a, b_ in zip(prof[:-1], prof[1:])])])
    wd = np.interp(np.arange(n), [0, 3, 5, n - 1], [.215, .225, .20, .19])
    for j, (yy, zz) in enumerate(prof):
        for i in range(m + 1): t = i / m * 2 - 1; V.append((t * wd[j], yy - (.045 * (1 - t * t) * -1 if j > 5 else 0) - (.03 * t * t if j > 5 else 0), zz + .018 * t * t * (j < 5))); U.append((t * .23 + .23, ln[j]))
    F = [(j * (m + 1) + i, j * (m + 1) + i + 1, (j + 1) * (m + 1) + i + 1, (j + 1) * (m + 1) + i) for j in range(n - 1) for i in range(m)]; p.add(V, F, l, uv=U, smooth=True)
    for s in (0, m): P = [V[j * (m + 1) + s] for j in range(n)]; [p.cyl(P[j], P[j + 1], .011, .011, b, 6) for j in range(n - 1)]
    for j in (0, n - 1): P = [V[j * (m + 1) + i] for i in range(m + 1)]; [p.cyl(P[i], P[i + 1], .011, .011, b, 6) for i in range(m)]
    for sx in (-1, 1): p.bar((sx * .215, -.20, .43), (sx * .235, -.235, 0), .030, .036, b); p.bar((sx * .20, .19, .47), (sx * .225, .285, 0), .030, .036, b)
    return p.done()
def dining_chair(c, x, y, z, turn, seat='leather_t', wood='teak_d'):
    q = Q; p = Piece('dining chair', c, x, y, z, turn); w = q[wood]; p.soft(0, -.01, .445, .47, .44, .055, .025, q[seat], .012, 0, n=[10, 10, 3]); p.box(-.23, .23, -.22, .20, .395, .425, w)
    for sx in (-1, 1): p.bar((sx * .21, -.20, .42), (sx * .235, -.25, 0), .034, .04, w); p.bar((sx * .21, .19, .30), (sx * .24, .27, 0), .034, .04, w); p.bar((sx * .21, .19, .30), (sx * .225, .25, .74), .034, .038, w)
    a = [(-.265, -.04, .715), (-.25, .17, .735), (-.15, .265, .75), (0, .29, .755), (.15, .265, .75), (.25, .17, .735), (.265, -.04, .715)]; [p.bar(i, j, .03, .085 if k in (1, 2, 3, 4) else .05, w) for k, (i, j) in enumerate(zip(a[:-1], a[1:]))]; return p.done()
def arm_chair(c, x, y, z, turn):
    """bedroom three: angular timber armchair, brown seat"""
    q = Q; p = Piece('timber armchair', c, x, y, z, turn); w = q['teak_d']; p.soft(0, -.02, .43, .46, .46, .06, .025, q['leather'], .012, 0, n=[8, 8, 3])
    for sx in (-1, 1): p.bar((sx * .25, -.30, 0), (sx * .25, -.13, .66), .036, .05, w); p.bar((sx * .25, .30, 0), (sx * .25, .13, .44), .036, .05, w); p.bar((sx * .25, .13, .42), (sx * .25, .27, .76), .036, .05, w); p.bar((sx * .25, -.24, .64), (sx * .25, .30, .765), .05, .035, w); p.bar((sx * .25, -.22, .40), (sx * .25, .20, .40), .03, .05, w)
    p.bar((-.25, .285, .745), (.25, .285, .745), .035, .10, w); p.bar((-.25, -.20, .39), (.25, -.20, .39), .03, .05, w); return p.done()
def sofa(c, x, y, z, L, n, turn):
    """living room sofa: teak frame, grey-beige cushions, a bolster at each end. x, y = middle of the front edge"""
    q = Q; p = Piece(f'sofa {n}', c, x, y, z, turn); w = q['red']; f = q['grey_cloth']; D = .80; i = L / 2
    for s in (-1, 1):
        X = s * (i - .035); p.box(X - .035, X + .035, -.01, .065, 0, .575, w); p.bar((X, D - .10, 0), (X, D - .03, .62), .07, .07, w); p.box(X - .05, X + .05, -.03, D - .02, .575, .61, w, .008, (0, 1, 0)); [p.box(X - .018, X + .018, .06, D - .08, a, a + .075, w, .004, (0, 1, 0)) for a in (.06, .175, .285)]
    p.box(-i + .07, i - .07, .0, .035, .20, .285, w); p.box(-i + .07, i - .07, D - .10, D - .06, .20, .285, w); cw = (L - .16) / n
    for k in range(n): cx = -i + .08 + cw * (k + .5); p.soft(cx, .335, .365, cw - .006, .66, .165, .045, f, .022, .004, n=[12, 14, 5]); p.soft(cx, .60, .665, cw - .006, .145, .48, .05, f, 0, .004, n=[12, 5, 12], T=rot('x', -14, (0, .58, .44)))
    for s in (-1, 1): X = s * (i - .175); p.cyl((X, .08, .535), (X, .55, .535), .085, .085, f, 18); p.cyl((X, .078, .535), (X, .070, .535), .078, .02, f, 18)
    p.bar((-i + .07, D - .045, .80), (i - .07, D - .045, .80), .035, .06, w); [p.bar((-i + .10 + (L - .20) * k / (n * 2), D - .075, .24), (-i + .10 + (L - .20) * k / (n * 2), D - .03, .80), .05, .022, w) for k in range(n * 2 + 1)]; return p.done()
def coffee_table(c, x, y, z, turn=0, props=True):
    q = Q; p = Piece('coffee table', c, x, y, z, turn); w = q['red']; L, W, H = 1.16, .62, .42
    for s in (-1, 1):
        for e in (-1, 1): p.box(s * (L / 2 - .035) - .035, s * (L / 2 - .035) + .035, e * (W / 2 - .035) - .035, e * (W / 2 - .035) + .035, 0, H, w)
        X = s * (L / 2 - .035); p.box(X - .025, X + .025, -W / 2 + .07, W / 2 - .07, H - .05, H, w, .003, (0, 1, 0)); p.box(X - .018, X + .018, -W / 2 + .07, W / 2 - .07, .06, .22, w, .004, (0, 1, 0)); [p.bar((X, -W / 2 + .07 + .12 * k, .23 if k % 2 else .37), (X, -W / 2 + .07 + .12 * (k + 1), .37 if k % 2 else .23), .022, .022, w) for k in range(4)]
    for e in (-1, 1): p.box(-L / 2 + .07, L / 2 - .07, e * (W / 2 - .035) - .022, e * (W / 2 - .035) + .022, H - .05, H, w); p.box(-L / 2 + .07, L / 2 - .07, e * (W / 2 - .035) - .022, e * (W / 2 - .035) + .022, .075, .125, w)
    for k in range(12): X = -L / 2 + .13 + k * .082; p.box(X - .024, X + .024, -W / 2 + .06, W / 2 - .06, .105, .125, q['walnut'], .002, (0, 1, 0))
    p.box(-L / 2 - .008, L / 2 + .008, -W / 2 - .008, W / 2 + .008, H, H + .012, q['blackg'], .003)
    if props: p.box(-.33, -.11, -.02, .13, H + .012, H + .042, q['paper'], .003); p.box(-.30, -.12, .0, .13, H + .043, H + .073, q['clay'], .003); plant(p, .06, .05, H + .012)
    return p.done()
def plant(p, x, y, z, s=1.):
    q = Q; p.lathe([(.02, z), (.045 * s, z + .015), (.055 * s, z + .05 * s), (.03 * s, z + .085 * s), (.025 * s, z + .10 * s), (.034 * s, z + .115 * s), (.0, z + .115 * s)], q['clay'], 14, (x, y)); r = p.r
    for _ in range(22): a, b = r.uniform(0, 6.28), r.uniform(.3, 1.2); d = np.array([math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b)]); o = np.array([x, y, z + .11 * s]); e = np.array([-math.sin(a), math.cos(a), 0]) * .016 * s; t = o + d * .11 * s; p.add([o, o + d * .06 * s + e, t, o + d * .06 * s - e], [(0, 1, 2, 3)], q['leaf'])
def kettle(p, x, y, z, m='navyblue'):
    q = Q; p.lathe([(.07, z), (.075, z + .01), (.066, z + .19), (.055, z + .215), (0, z + .22)], q[m], 16, (x, y)); p.bar((x + .068, y, z + .18), (x + .115, y, z + .17), .025, .02, q[m]); p.bar((x + .112, y, z + .18), (x + .105, y, z + .05), .025, .02, q[m])
def tray(p, x, y, z, w=.24, d=.14):
    q = Q; p.box(x - w / 2, x + w / 2, y - d / 2, y + d / 2, z, z + .035, q['teak_d'], .003); [p.cyl((x + a, y + b, z + .03), (x + a, y + b, z + .105), .028, .032, q['glass'], 12) for a, b in ((-.06, -.02), (.0, .03), (.06, -.02))]
def caddy(p, x, y, z): q = Q; p.box(x - .15, x + .15, y - .10, y + .10, z, z + .08, q['blackm'], .004); [p.box(x - .135 + .095 * i, x - .055 + .095 * i, y - .085, y + .085, z + .078, z + .082, q['walnut'], .001) for i in range(3)]
def fridge_box(c, x, y, z, turn, w, d, h, wood, side=True):
    """cabinet with the small black fridge; front towards -y, back at +y"""
    q = Q; p = Piece('minibar', c, x, y, z, turn); m = q[wood]; p.box(-w / 2, w / 2, 0, d, h - .03, h, m); [p.box(s * w / 2 - (.03 if s > 0 else 0), s * w / 2 + (.03 if s < 0 else 0), .0, d, 0, h - .03, m) for s in (-1, 1)]; p.box(-w / 2 + .03, w / 2 - .03, .02, d, .11, .135, m); p.box(-w / 2 + .05, w / 2 - .06, .035, d - .02, .14, h - .07, q['blackm'], .008); p.box(-w / 2 + .05, w / 2 - .06, .028, .036, h - .13, h - .075, q['blackg'], .002); p.box(w / 2 - .16, w / 2 - .09, .026, .034, h - .30, h - .12, q['paper'], 0); return p
def night_table(c, x, y, z, turn=0, what='tray'):
    q = Q; p = Piece('bedside table', c, x, y, z, turn); m = q['teak_d']; p.box(-.19, .19, -.16, .16, .55, .575, m); [p.box(s * .19 - (.02 if s > 0 else 0), s * .19 + (.02 if s < 0 else 0), -.16, .16, .30, .55, m) for s in (-1, 1)]; p.box(-.17, .17, -.15, .16, .30, .42, m); p.box(-.165, .165, -.164, -.15, .31, .415, q['teak'], .003); p.cyl((0, -.164, .365), (0, -.18, .365), .012, .014, q['brass'], 8); p.box(-.17, .17, .14, .16, .42, .55, m)
    for sx in (-1, 1): [p.cyl((sx * .14, sy * .11, .30), (sx * .165, sy * .135, 0), .020, .012, m, 8) for sy in (-1, 1)]
    (tray(p, 0, 0, .575, .24, .15) if what == 'tray' else plant(p, 0, 0, .575, 1.15)); return p.done()
def box_table(c, x, y, z, w=.55, d=.45, h=.45): q = Q; p = Piece('bedside box', c, x, y, z); m = q['teal']; p.box(-w / 2, w / 2, -d / 2, d / 2, h - .022, h, m); p.box(-w / 2, w / 2, -d / 2, d / 2, 0, .022, m); [p.box(s * w / 2 - (.022 if s > 0 else 0), s * w / 2 + (.022 if s < 0 else 0), -d / 2, d / 2, .02, h - .02, m) for s in (-1, 1)]; p.box(-w / 2 + .02, w / 2 - .02, d / 2 - .02, d / 2, .02, h - .02, m); return p.done()
def rug(c, x, y, z, w, d, mat, turn=0, h=.03, shag=.012, n=None, fringe=False):
    """shaggy or flat rug; x, y = middle"""
    q = Q; p = Piece('rug', c, x, y, z, turn); r = p.r; st = .018 if shag else .2; nx, ny = max(2, int(w / st)), max(2, int(d / st)); V = []
    for j in range(ny + 1):
        for i in range(nx + 1): e = min(i, nx - i, j, ny - j); hh = h * ((.004 / h if shag else .5) if e == 0 else .8 if e == 1 else 1); V.append((-w / 2 + w * i / nx + (r.uniform(-1, 1) * .006 if shag else 0), -d / 2 + d * j / ny + (r.uniform(-1, 1) * .006 if shag else 0), hh + (r.uniform(-1, 1) * shag if e else 0)))
    F = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]; U = [((a[0] + w / 2), (a[1] + d / 2)) for a in V]; p.add(V, F, q[mat], uv=U, smooth=bool(shag))
    if fringe: [p.bar((s * w / 2, -d / 2 + .02 + k * .03, .006), (s * (w / 2 + .05), -d / 2 + .02 + k * .03 + r.uniform(-.01, .01), .004), .008, .006, q[mat], 0) for s in (-1, 1) for k in range(int((d - .02) / .03))]
    return p.done()
def wardrobe(c, x, y, z, turn, w, d, h, doors, mirror, wood='teak_d', cut=False, low=.80, seed=0):
    """cupboard: doors above an open recess, one door with a mirror; front towards -y. cut: sliced at the height of the cut walls"""
    q = Q; p = Piece(f'wardrobe {seed}', c, x, y, z, turn); m = q[wood]; H = 1.05 if cut else h; E = q['cut'] if cut else m; [p.box(s * w / 2 - (.025 if s > 0 else 0), s * w / 2 + (.025 if s < 0 else 0), 0, d, 0, H, m, .003) for s in (-1, 1)]; p.box(-w / 2 + .02, w / 2 - .02, d - .02, d, 0, H, m, .001, (0, 0, 1)); p.box(-w / 2 + .02, w / 2 - .02, .03, d - .02, low - .02, low, m)
    p.box(-w / 2 + .02, w / 2 - .02, .02, d - .02, .10, .125, q['teak'], .002); dw = (w - .05) / doors
    for i in range(doors):
        a = -w / 2 + .025 + dw * i; p.box(a + .002, a + dw - .002, -.018, .002, low, H - .03 * (not cut), m, .002, (0, 0, 1))
        if i == mirror and not cut: p.box(a + .10, a + dw - .07, -.022, -.017, low + .08, H - .14, q['mirror'], 0)
        if not cut: X = a + dw - .05 if i < doors - 1 else a + .05; p.bar((X, -.045, low + .38), (X, -.045, low + .70), .016, .016, q['blackm'], .001)
    if cut: [p.box(*e, H - .003, H + .001, q['cut'], 0) for e in ((-w / 2, -w / 2 + .03, -.018, d), (w / 2 - .03, w / 2, -.018, d), (-w / 2, w / 2, d - .025, d), (-w / 2, w / 2, -.018, .008))]
    else: p.box(-w / 2 - .03, w / 2 + .03, -.045, d, h - .03, h, m, .006)
    return p.done()
def open_cabinet(c, x, y, z, turn, w, d, h, wood='teak'):
    q = Q; p = Piece('open cabinet', c, x, y, z, turn); m = q[wood]; p.box(-w / 2, w / 2, 0, d, h - .03, h, m); [p.box(s * w / 2 - (.025 if s > 0 else 0), s * w / 2 + (.025 if s < 0 else 0), 0, d, 0, h - .03, m, .003) for s in (-1, 1)]; p.box(-w / 2 + .02, w / 2 - .02, d - .02, d, 0, h - .03, m, .001); [p.box(-w / 2 + .03, w / 2 - .03, .03 + .05 * k, .065 + .05 * k, .11, .13, m, .002) for k in range(int((d - .06) / .05))]; return p
def tv_unit(c, x, y, z, turn):
    q = Q; p = Piece('tv unit', c, x, y, z, turn); m = q['teak_d']; L, D = 1.15, .34; p.box(-L / 2, L / 2, 0, D, .46, .49, m); p.box(-.02, L / 2, 0, D, .14, .17, m); [p.box(a, a + .025, 0, D, .17, .46, m) for a in (L / 2 - .025, .17, -.03)]; p.box(-.01, .18, .005, .02, .17, .46, m, .002); p.box(.19, L / 2 - .02, .02, D, .305, .325, m); p.bar((-L / 2 + .02, D / 2, .46), (-.02, D / 2, .16), D, .025, m); [p.cyl((-.35, e, .28), (-.48, e, 0), .02, .014, m, 8) for e in (.05, D - .05)]; [p.box(L / 2 - .07, L / 2 - .02, e - .025, e + .025, 0, .14, m) for e in (.04, D - .04)]
    p.box(-.47, .41, D / 2 - .02, D / 2 + .02, .57, 1.09, q['blackm'], .006); p.box(-.46, .40, D / 2 - .023, D / 2 - .019, .585, 1.08, q['blackg'], 0); [p.bar((e, .03, .50), (e, D - .04, .50), .02, .015, q['blackm']) for e in (-.35, .33)]; [p.bar((e, D / 2, .50), (e, D / 2, .57), .02, .02, q['blackm']) for e in (-.35, .33)]; return p.done()
def desk(c, x, y, z, turn): q = Q; p = Piece('side desk', c, x, y, z, turn); m = q['walnut']; p.box(-.37, .37, 0, .40, .58, .62, m); p.box(-.36, -.32, .01, .39, 0, .58, m); p.box(.32, .36, .01, .39, 0, .58, m); p.box(-.32, .32, .36, .385, .12, .58, m); return p.done()
def dining(c, x, y, z, turn=90):
    q = Q; p = Piece('dining table', c, x, y, z, turn); m = q['teak_d']; L, W, H = 1.80, .88, .76; p.box(-L / 2, L / 2, -W / 2, W / 2, H - .045, H, m, .014)
    for s in (-1, 1): X = s * (L / 2 - .28); [p.bar((X + .0, e * .40, 0), (X, -e * .34, H - .045), .055, .085, m) for e in (-1, 1)]; p.box(X - .04, X + .04, -W / 2 + .06, W / 2 - .06, H - .075, H - .045, m)
    for i in range(3): [p.box(-.80 + .56 * i, -.80 + .56 * i + .44, e * .24 - .15, e * .24 + .15, H, H + .004, q['mat_cloth'], .001) for e in (-1, 1)]
    p.box(-.17, .17, -.09, .09, H + .004, H + .018, paint('r tray yellow', '#cfc98a', .5), .004); [p.cyl((a, b, H + .018), (a, b, H + .105), .03, .034, paint('r green glass', '#7fa08a', .15, alpha=.75), 12) for a, b in ((-.12, -.04), (-.12, .04), (-.05, -.04), (-.05, .04))]
    for a in (.02, .10): p.lathe([(.036, H + .018), (.038, H + .03), (.038, H + .19), (.016, H + .25), (.014, H + .30), (.0, H + .30)], q['glass'], 14, (a, .0)); p.cyl((a, 0, H + .30), (a, 0, H + .315), .016, .012, q['paper'], 10)
    p.box(.20, .44, -.065, .065, H + .004, H + .08, q['teak'], .004); p.box(.26, .40, -.05, .05, H + .08, H + .13, q['paper'], .01); return p.done()
def bench(c, x, y, z, L, W, H, turn=90):
    q = Q; p = Piece('bench', c, x, y, z, turn); m = q['teak_d']; n = int(L / .075)
    for k in range(n): X = -L / 2 + .035 + (L - .07) * k / (n - 1); p.box(X - .025, X + .025, -W / 2 + .03, W / 2 - .03, H - .028, H - .002, m, .004, (0, 1, 0))
    for e in (-1, 1): p.box(-L / 2, L / 2, e * (W / 2 - .018) - .018, e * (W / 2 - .018) + .018, H - .055, H, m); [p.box(s * (L / 2 - .03) - .028, s * (L / 2 - .03) + .028, e * (W / 2 - .03) - .028, e * (W / 2 - .03) + .028, 0, H - .05, m) for s in (-1, 1)]; p.box(-L / 2 + .05, L / 2 - .05, e * (W / 2 - .03) - .012, e * (W / 2 - .03) + .012, .12, .16, m)
    return p.done()
def wall_cushion(c, x, y0, y1, z0, z1):
    q = Q; p = Piece('leather wall cushion', c, x, (y0 + y1) / 2, 0, 90); L = y1 - y0; n = 14; [p.soft(-L / 2 + L * (k + .5) / n, 0, (z0 + z1) / 2, L / n + .004, .09, z1 - z0, .022, q['leather_t'], 0, 0, n=[4, 3, 8]) for k in range(n)]; return p.done()
def bunk_bed(c, x0, x1, y0, yu, y1, z):
    """double bed below (front edge y0), single above (front edge yu), lattice ends, all dark polished wood"""
    q = Q; L = x1 - x0; p = Piece('bunk bed', c, x0, y0, z); m = q['walnut']; u = yu - y0; B = y1 - y0; l = q['linen']
    for X in (.04, L - .04):
        for Y in (u + .04, B - .04): p.box(X - .042, X + .042, Y - .042, Y + .042, 0, 1.84, m, .006); p.box(X - .058, X + .058, Y - .058, Y + .058, 1.84, 1.87, m, .006)
        p.box(X - .042, X + .042, .0, .085, 0, .46, m, .006); p.box(X - .056, X + .056, -.014, .099, .46, .485, m); [p.box(X - .025, X + .025, .08, u, a, a + .06, m, .004, (0, 1, 0)) for a in (.20, .39)]; p.box(X - .02, X + .02, u / 2 + .02, u / 2 + .07, .24, .40, m)
        for k in range(8): a = .42 + .125 * k; p.box(X - .018, X + .018, u + .08, B - .08, a, a + .04, m, .004, (0, 1, 0))
        for k in range(5): Y = u + .08 + (B - u - .16) * (k + 1) / 6; p.box(X - .016, X + .016, Y - .02, Y + .02, .36, 1.32, m, .004, (0, 0, 1))
        p.box(X - .02, X + .02, u + .08, B - .08, .20, .40, m, .004, (0, 1, 0)); p.box(X - .02, X + .02, u + .08, B - .08, 1.33, 1.56, m, .004, (0, 1, 0)); p.bar((X, u + .08, 1.80), (X, B - .08, 1.80), .035, .05, m)
    p.box(.06, L - .06, .012, .05, .20, .325, m, .005); p.box(.06, L - .06, B - .05, B - .02, .20, .325, m, .005); [p.box(.06, L - .06, a, b, 1.33, 1.47, m, .005) for a, b in ((u + .02, u + .06), (B - .06, B - .02))]
    for Y in (u + .04, B - .04): p.box(.06, L - .06, Y - .02, Y + .02, 1.795, 1.84, m, .004); [p.box(.06 + (L - .12) * k / 6 - .018, .06 + (L - .12) * k / 6 + .018, Y - .016, Y + .016, 1.46, 1.80, m, .004, (0, 0, 1)) for k in range(7)]
    p.box(.06, L - .06, u + .05, B - .05, 1.47, 1.49, q['teak_d'], .001); p.soft(L / 2, (u + B) / 2, 1.585, L - .12, B - u - .10, .19, .05, l, .01, .004, n=[24, 14, 5]); p.soft(L / 2 - .01, B / 2 + .0, .415, L - .10, B - .11, .20, .055, l, .012, .005, n=[24, 20, 5]); p.box(.06, L - .06, .05, B - .05, .28, .31, q['teak_d'], .001)
    for (a, b, zz, t) in ((L - .20, .32, .60, 42), (L - .19, .80, .60, 46), (L - .20, (u + B) / 2, 1.79, 40)): r1, r2, r3 = rot('x', t), rot('z', -90 + p.r.uniform(-6, 6)), np.array([a, b, zz]); p.pillow(.66, .44, .15, l, lambda V: r2(r1(V)) + r3)
    p.soft(.30, .52, .565, .46, .72, .10, .045, q['duvet'], .02, .012, n=[12, 16, 4], T=rot('z', 6, (.3, .5, 0))); p.soft(.33, .56, .655, .40, .60, .08, .035, q['duvet'], .02, .012, n=[12, 16, 4], T=rot('z', -5, (.3, .5, 0))); p.soft(.33, .58, .715, .26, .42, .04, .018, l, .006, .006, n=[8, 12, 3], T=rot('z', 10, (.3, .5, 0))); return p.done()
def red_table(c, x, y, z):
    q = Q; p = Piece('red table', c, x, y, z); m = q['red']; p.box(-.31, .31, -.27, .27, .385, .42, m, .006); p.box(-.29, .29, -.25, .25, .13, .15, m)
    for s in (-1, 1): [p.box(s * .28 - .024, s * .28 + .024, e * .24 - .024, e * .24 + .024, 0, .385, m) for e in (-1, 1)]
    p.lathe([(.0, .435), (.20, .436), (.225, .430), (.23, .421)], q['char_rug'], 28, (0, 0), 1.15, .95); return p.done()
def leather_sofa(c, x, y, z, turn, n, L, D=.95):
    """low brown leather sofa: puffed seats with a cross seam, tall leaning backs tucked at the middle, smooth shell behind, metal feet"""
    q = Q; p = Piece(f'leather sofa {n}', c, x, y, z, turn); l = q['sofa_l']; w = L / n; p.soft(0, D / 2 + .02, .19, L - .06, D - .12, .22, .10, l, 0, 0, n=[14, 10, 5]); line = lambda v, d, r: d * np.exp(-(v / r) ** 2)
    for k in range(n):
        X = -L / 2 + w * (k + .5)
        def seat(V): V = np.array(V); up = np.clip((V[:, 2] - .30) / .12, 0, 1); V[:, 2] -= up * (line(V[:, 1] - .40, .030, .035) + line(V[:, 0] - X, .020, .03) * (V[:, 1] > .40)) ; V[:, 2] -= np.clip(.12 - V[:, 1], 0, 1) ** 2 * 3.0; return V
        p.soft(X, .345, .345, w + .014, .76, .23, .112, l, .040, .010, n=[20, 24, 7], T=seat, side=.3)
        def back(V):
            V = np.array(V); f = np.clip((.70 - V[:, 1]) / .11, 0, 1); u, h = V[:, 0] - X, V[:, 2] - .60; V[:, 1] += f * (line(h, .035, .035) + line(u - h * .9, .022, .03) * (abs(h) < .2) + line(u + h * .9, .022, .03) * (abs(h) < .2) - .03 * np.cos(np.clip(h / .28, -1, 1) * math.pi)); return rot('x', -24, (0, .70, .38))(V)
        p.soft(X, .70, .60, w + .010, .22, .62, .105, l, 0, .007, n=[22, 6, 26], T=back, side=.3)
    p.soft(0, .745, .42, L - .03, .12, .50, .06, l, 0, 0, n=[16, 4, 10], T=rot('x', -22, (0, .72, .30)))
    for s in (-1, 1): [p.bar((s * (L / 2 - .16), e, 0), (s * (L / 2 - .20), e, .14), .03, .03, q['steel']) for e in (.16, D - .16)]
    return p.done()
def hex_table(c, x, y, z):
    """small six-sided table of striped rosewood: flat top, three rounded sides, openings between, hairpin legs"""
    q = Q; p = Piece('hexagon table', c, x, y, z, 12); m = q['rosewood']; h0, h1 = .17, .42; a = [math.radians(60 * k + 30) for k in range(6)]; R = lambda r, zz: [(r * math.cos(t) * 1.08, r * math.sin(t) * .94, zz) for t in a]; rings = [(.19, h0 - .005), (.27, h0 + .015), (.315, h0 + .07), (.325, h0 + .13), (.31, h1 - .055), (.275, h1 - .018), (.225, h1)]; V = np.array([v for r, zz in rings for v in R(r, zz)]); st = lambda W: [(w_[1] + .3, w_[0] + w_[2]) for w_ in W]
    F = [(j * 6 + i, j * 6 + (i + 1) % 6, j * 6 + 6 + (i + 1) % 6, j * 6 + 6 + i) for j in range(6) for i in (0, 2, 4)]; p.add(V, F, m, uv=st(V)); W = V * np.array([.93, .93, 1]); p.add(W, [f[::-1] for f in F], m, uv=st(W)); tp = V[-6:]; p.add(np.concatenate([tp, tp - [0, 0, .022]]), [tuple(range(6)), tuple(range(11, 5, -1))] + [(i, 6 + i, 6 + (i + 1) % 6, (i + 1) % 6) for i in range(6)], m, uv=st(np.concatenate([tp, tp]))); bt = V[:6]; p.add(np.concatenate([bt, bt + [0, 0, .02]]), [tuple(range(5, -1, -1)), tuple(range(6, 12))] + [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)], m, uv=st(np.concatenate([bt, bt])))
    for k in (0, 120, 240): t = math.radians(k + 30); [p.cyl((.18 * math.cos(t + e), .17 * math.sin(t + e), h0 + .01), (.26 * math.cos(t), .24 * math.sin(t), 0), .006, .006, q['blackm'], 6) for e in (-.22, .22)]
    return p.done()
def bookshelf(c, x, y, z, turn):
    q = Q; p = Piece('bookshelf', c, x, y, z, turn); m = q['teak_d']; w, d, h = .74, .29, 1.64; [p.box(s * w / 2 - (.03 if s > 0 else 0), s * w / 2 + (.03 if s < 0 else 0), 0, d, 0, h, m, .004) for s in (-1, 1)]; p.box(-w / 2, w / 2, d - .015, d, 0, h, q['walnut'], .001); [p.box(-w / 2 + .02, w / 2 - .02, 0, d, a, a + .025, m, .003) for a in (.02, .44, .72, 1.02, 1.30, h - .025)]; p.box(-w / 2 + .02, w / 2 - .02, -.002, .02, 1.02, 1.13, m); p.box(.08, .10, 0, d, 1.32, h - .02, m)
    p.box(-.20, .12, .03, .25, .045, .34, q['paper'], .01); p.box(-.21, .13, .025, .255, .32, .38, paint('r battery blue', '#3c5f9c', .5), .008); p.box(-.28, .02, .04, .26, .465, .60, q['blackm'], .008); p.box(.02, .12, .03, .26, .465, .60, q['paper'], .008); return p.done()
def tv_shelf(c, x, y, z, turn):
    q = Q; p = Piece('stepped shelf', c, x, y, z, turn); m = q['teak_d']; t = .02; p.box(-.55, .20, 0, .30, .62, .64, m); p.box(-.55, .45, -.05, .30, .40, .42, m); p.box(-.55, .45, -.05, .30, .02, .04, m); [p.box(a, a + t, 0, .30, .04, b, m, .002) for a, b in ((-.55, .62), (.43, .40), (-.02, .40), (.18, .62))]; p.box(-.53, .18, .28, .30, .42, .62, q['walnut'], .001); return p.done()
def console(c, x, y0, y1, yf, z, s):
    """wall shelf of dark wood that folds down into one slanting leg; s = -1: on a wall to the east, +1: on a wall to the west"""
    q = Q; p = Piece('console', c, x, 0, z); m = q['mahog']; D = .36; a, b = (-D, 0) if s < 0 else (0, D); p.box(a, b, y0, y1, .66, .70, m, .008, (0, 1, 0)); L = math.hypot(y0 - yf, .68); an = math.degrees(math.atan2(y0 - yf, .68)); p.box(a, b, y0, y0 + .045, -L + .68, .70, m, .008, (0, 0, 1), T=rot('x', -an, (0, y0, .68))); X = (a + b) / 2
    kettle(p, X, y1 - .16, .70, 'blackm'); tray(p, X, y1 - .42, .70, .16, .24); p.box(X - .10, X + .10, y1 - .85, y1 - .57, .70, .78, q['blackm'], .004); p.cyl((X + .05, y1 - .06, .70), (X + .05, y1 - .06, .92), .03, .03, q['glass'], 10); return p.done()
def slats(c, x0, x1, y, z0, z1, n=14):
    q = Q; p = Piece('slatted panel', c, x0, y, 0); w = .07; [p.box(a, a + w, -.06, 0, z0, z1, q['slat'], .004, (0, 0, 1)) for a in np.linspace(0, x1 - x0 - w, n)]; return p.done()
def tripod_lamp(c, x, y, z): q = Q; p = Piece('tripod lamp', c, x, y, z); [p.cyl((.02 * math.cos(t), .02 * math.sin(t), .62), (.19 * math.cos(t), .19 * math.sin(t), 0), .012, .010, q['teak'], 8) for t in (0.3, 2.4, 4.5)]; p.lathe([(.12, .58), (.135, .86)], q['paper'], 20); p.lathe([(.0, .86), (.135, .861)], q['paper'], 20); return p.done()
def bathset(c, x, y, z, turn, van, wc, scr, sd=.95, marble=None, width=None):
    """black wall-hung toilet, black bowl on a ribbed terracotta vanity with granite top, glass screen; the wall with the fittings is at +y, local x along it"""
    q = Q; p = Piece('bath fittings', c, x, y, z, turn); w = .66; d = .46; p.box(van - w / 2, van + w / 2, -d, 0, .79, .825, q['counter'], .012); p.box(van - w / 2 + .03, van + w / 2 - .03, -d + .035, 0, .25, .79, q['terra'], .03); [p.cyl((van - w / 2 + .05 + .036 * k, -d + .035, .26), (van - w / 2 + .05 + .036 * k, -d + .035, .785), .014, .014, q['terra'], 6) for k in range(16)]
    p.lathe([(.12, .825), (.19, .87), (.215, .945), (.20, .945), (.16, .88), (.0, .865)], q['glaze'], 26, (van, -.24), 1.12, .86); p.bar((van + .05, 0, 1.02), (van + .05, -.17, 1.02), .03, .02, q['brass']); p.box(wc - .24, wc + .24, -.14, 0, 0, 1.04, marble or q['grey'], .004)
    p.lathe([(.06, .14), (.13, .18), (.175, .30), (.182, .385)], q['glaze'], 26, (wc, -.44), 1., 1.55); p.lathe([(.0, .425), (.15, .425), (.185, .41), (.188, .388)], q['blackm'], 26, (wc, -.44), 1., 1.5); p.box(wc - .17, wc + .17, -.30, -.14, .20, .42, q['glaze'], .03); p.box(wc - .11, wc + .11, -.146, -.139, .86, 1.0, q['brass'], .002)
    p.box(scr - .005, scr + .005, -sd, 0, .02, 1.05, q['glass'], 0); return p.done()
def kitchen(c):
    """no photo of this room: plain counters, sink, hob and fridge"""
    q = Q; p = Piece('kitchen', c, 0, 0, FL); W = q['white']; g = q['counter']; p.box(3.95, 7.10, 4.36, 4.95, .10, .84, W, .004); p.box(3.93, 7.12, 4.33, 4.96, .84, .88, g, .006); p.box(6.52, 7.12, 3.62, 4.35, .10, .84, W, .004); p.box(6.50, 7.13, 3.60, 4.36, .84, .88, g, .006); [p.box(3.97 + .62 * k, 4.57 + .62 * k, 4.345, 4.36, .12, .82, W, .006) for k in range(4)]; p.box(4.9, 5.5, 4.45, 4.85, .878, .884, q['steel'], .002); p.box(5.9, 6.45, 4.42, 4.86, .88, .892, q['blackg'], .004); [p.cyl((a, b, .892), (a, b, .905), .06, .06, q['blackm'], 14) for a, b in ((6.05, 4.64), (6.30, 4.64))]; p.done()
# ================================================================ the rooms: every piece where the photos show it
def bed1(c=F1):
    bed(c, 4.69, .62, FL, 1.83, 2.10, duvet=1.15, seed=1, hx=-.09); p = Piece('towels', c, 4.69, .62, FL); swan(p, -.42, -1.42, .575, -1); swan(p, .42, -1.42, .575, 1); p.done()
    night_table(c, 3.545, .44, FL); rug(c, 4.62, -1.54, FL, 1.50, .64, 'navy'); rug(c, 6.05, .40, FL, .66, .38, 'char_rug', fringe=True, h=.02, shag=.006)
    p = fridge_box(c, 2.86, -2.065, FL, 90, .60, .48, .78, 'teak'); p.done(); wardrobe(c, 2.78, -1.295, FL, 90, .94, .40, 2.0, 2, 0, 'teak', CUT_TALL, .88, 1); p = open_cabinet(c, 2.78, -.455, FL, 90, .72, .40, .78); kettle(p, .18, .20, .78); caddy(p, -.14, .22, .78); p.cyl((.02, .28, .78), (.02, .28, 1.0), .032, .032, Q['glass'], 10); p.done()
    round_chair(c, 6.66, -.30, FL, -14); round_chair(c, 6.78, -2.02, FL, 205); glass_table(c, 6.72, -1.15, FL, .86, .74, .45, mat='walnut')
def bed2(c=F1):
    bed(c, -3.745, .20, FL, 1.83, 2.0, duvet=.92, seed=2); night_table(c, -2.63, .02, FL, what='plant'); rug(c, -3.72, -2.0, FL, 1.52, .64, 'navy'); rug(c, -4.93, -.03, FL, .62, .38, 'char_rug', fringe=True, h=.02, shag=.006)
    p = fridge_box(c, -2.84, -2.41, FL, -90, .64, .40, .67, 'mahog'); kettle(p, -.20, .22, .67); tray(p, .0, .20, .67, .20, .15); caddy(p, .15, .24, .67); p.done(); wardrobe(c, -6.11, -.175, FL, 0, 1.50, .37, 1.93, 3, 1, 'teak_d', False, .78, 2)
    slipper_chair(c, -6.20, -.98, FL, 57); slipper_chair(c, -6.25, -3.02, FL, 125); pouf(c, -5.52, -1.46, FL); pouf(c, -5.45, -2.97, FL); glass_table(c, -6.33, -2.03, FL, .74, .74, .46, mat='mahog')
def living(c=F1):
    sofa(c, 1.31, -.73, FL, 2.02, 4, -90); sofa(c, -.01, -2.53, FL, 1.70, 3, 180); coffee_table(c, -.08, -1.20, FL); tv_unit(c, -1.82, -1.45, FL, 90); desk(c, -1.79, .69, FL, 90); rug(c, -1.01, 3.13, FL, .80, 1.28, 'kilim', h=.008, shag=0)
    dining(c, 1.05, 2.84, FL); bench(c, 1.87, 2.98, FL, 1.54, .36, .45); dining_chair(c, .66, 3.36, FL, 90); dining_chair(c, .66, 2.52, FL, 90); wall_cushion(c, 2.083, 2.09, 3.90, FL + .84, FL + 1.29)
    q = Q; p = Piece('washbasin', c, 2.78, 1.13, FL, -90); p.box(-.37, .37, -.40, 0, .06, .78, q['walnut'], .004, (0, 0, 1)); p.box(-.37, .37, -.43, 0, .78, .81, q['counter'], .004); p.lathe([(.10, .81), (.17, .84), (.21, .935), (.20, .94), (.15, .86), (.0, .845)], q['ceramic'], 26, (.02, -.21), 1.1, .8); p.cyl((.02, -.05, .81), (.02, -.05, .98), .016, .014, q['steel'], 10); p.bar((.02, -.05, .97), (.02, -.15, .96), .022, .016, q['steel']); p.done(); rug(c, 2.0, 1.13, FL, .36, .62, 'brown_rug', h=.018, shag=.006)
def bunk(c=F1):
    q = Q; bunk_bed(c, -4.40, -2.45, 3.74, 4.06, 4.95, FL); red_table(c, -5.53, 4.58, FL); lattice_chair(c, -6.20, 4.68, FL, 86); lattice_chair(c, -4.97, 4.70, FL, -93); rug(c, -3.29, 3.46, FL, 1.15, .42, 'beige_rug', h=.012, shag=.002); wardrobe(c, -6.08, 2.47, FL, 180, .88, .35, 2.0, 2, 1, 'teak_d', CUT_TALL, .86, 3)
    p = Piece('window seat', c, XW, 0, FL); m = q['mahog']
    for y0, y1, n in ((2.14, 2.66, 0), (4.14, 4.84, 1)):    # side cabinets, 1.15 m high, cut with the wall
        p.box(0, .35, y0, y0 + .025, 0, 1.05, m, .002, (0, 0, 1)); p.box(0, .35, y1 - .025, y1, 0, 1.05, m, .002, (0, 0, 1)); p.box(0, .02, y0, y1, 0, 1.05, m, .001, (0, 0, 1)); p.box(0, .35, y0, y1, .0, .10, m, .002); p.box(0, .34, y0 + .02, y1 - .02, .60, .625, m, .002)
        if not n: p.box(.33, .35, y0, y1, 0, 1.05, m, .002, (0, 0, 1)); p.box(0, .35, y0, y1, 1.046, 1.05, q['cut'], 0)
        else: tray(p, .17, 4.62, .625, .14, .22); kettle(p, .16, 4.28, .625, 'blackm')
    p.box(0, .36, 2.66, 4.14, .47, .51, m, .004, (0, 1, 0)); p.soft(.18, 3.40, .55, .35, 1.46, .08, .03, q['linen'], .006, .004, n=[8, 26, 3]); p.box(.30, .335, 3.38, 3.42, 0, .47, m); p.done()
def baths1(c=F1):
    q = Q; bathset(c, -5.7, 1.975, FL, 0, .67, -.10, -.36, 1.0, q['black']); bathset(c, -3.45, .345, FL, 180, .70, -.02, -.34, .95, q['blue']); bathset(c, XE - .015, 1.95, FL, -90, .62, -.10, -.50, .95, q['green']); kitchen(c)
def bed3(c=F0):
    bed(c, -5.12, -1.08, GP, 1.80, 1.96, kind='box', seed=3, head='head_g'); slats(c, -5.99, -4.20, -1.08, -3.53, TOP0); box_table(c, -6.30, -1.36, GP, .44, .46, .43); rug(c, -5.10, -3.44, GP, 1.52, .64, 'navy')
    q = Q; p = Piece('low table', c, -6.62, -2.20, GP, 90); m = q['red']; p.box(-.48, .48, -.21, .21, .40, .435, m); p.box(-.45, .45, -.18, .18, .12, .145, m); [p.box(a * .44 - .03, a * .44 + .03, b * .17 - .03, b * .17 + .03, 0, .40, m) for a in (-1, 1) for b in (-1, 1)]; p.done(); arm_chair(c, -6.56, -3.08, GP, 168); arm_chair(c, -6.64, -1.50, GP, 14)
    console(c, -2.43, -2.15, -1.09, -2.58, GF, -1); wardrobe(c, -2.81, -.02, GF, -90, .92, .36, 2.0, 2, 1, 'teak_d', CUT_TALL, .86, 4); tripod_lamp(c, -3.92, .22, GF); rug(c, -3.90, -.48, GF, .40, .62, 'char_rug', h=.02, shag=.006, fringe=True); bathset(c, -5.55, .435, GF, 0, .62, -.08, -.52, .95, q['ochre'])
def bed4(c=F0):
    bed(c, 5.14, -1.08, GP, 1.80, 1.96, kind='box', seed=4, head='head_g', flat=True); slats(c, 4.24, 6.04, -1.08, -3.47, TOP0); box_table(c, 6.36, -1.34, GP, .46, .46, .43); rug(c, 5.28, -3.44, GP, 1.52, .64, 'navy'); glass_table(c, 6.68, -2.12, GP, .78, .74, .44, mat='red'); lattice_chair(c, 6.72, -2.98, GP, 190); lattice_chair(c, 6.84, -1.46, GP, -8)
    q = Q; console(c, 2.37, -2.20, -1.09, -2.58, GF, 1); wardrobe(c, 2.75, .0, GF, 90, .88, .36, 2.0, 2, 0, 'teak', CUT_TALL, .86, 5); rug(c, 3.78, -.48, GF, .40, .66, 'char_rug', h=.02, shag=.006, fringe=True); bathset(c, 5.55, .435, GF, 0, -.62, .08, .52, .95, q['ochre'])
def sunken(c=F0):
    leather_sofa(c, .56, -1.32, PIT, -90, 3, 1.96); leather_sofa(c, -.66, -1.14, PIT, 90, 2, 1.48); hex_table(c, .0, -.90, PIT); bookshelf(c, -1.89, .06, RIM, 90); tv_shelf(c, -1.86, -1.35, RIM, 90)
# ================================================================ lights, as on the night photos
WARM, AMBER = (1, .70, .40), (1, .55, .22)
def unseen(c, V, F, color, radiance):
    """a body that gives light but that the camera looks straight through (kit3d.render makes every lamp visible again, so hiding the object does not help)"""
    n_ = 'r unseen %02x%02x%02x %.3g' % (*[int(v * 255) for v in color], radiance); m = bpy.data.materials.get(n_)
    if not m:
        m = bpy.data.materials.new(n_); m.use_nodes = True; n = m.node_tree.nodes; L = m.node_tree.links; e = n.new('ShaderNodeEmission'); e.inputs[0].default_value = (*color, 1); e.inputs[1].default_value = radiance; t = n.new('ShaderNodeBsdfTransparent'); p = n.new('ShaderNodeLightPath'); g = n.new('ShaderNodeNewGeometry'); k = n.new('ShaderNodeMath'); k.operation = 'MAXIMUM'; L.new(p.outputs['Is Camera Ray'], k.inputs[0]); L.new(g.outputs['Backfacing'], k.inputs[1]); x = n.new('ShaderNodeMixShader'); L.new(k.outputs[0], x.inputs[0]); L.new(e.outputs[0], x.inputs[1]); L.new(t.outputs[0], x.inputs[2]); L.new(x.outputs[0], n['Material Output'].inputs[0])
    return mesh('lamp glow', V, F, m, c, smooth=False)
def lamp(c, kind, x, y, z, power, color=WARM, size=.12, spot=130, to=None):
    """SPOT: a ceiling spot. POINT: a bare bulb of radius size. AREA: a sheet (w, d) facing down, or towards the point 'to'; w lies level"""
    p = np.array([*wf(x, y), z])
    if kind == 'POINT':
        r = size; V = [p + r * np.array([math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), math.cos(a)]) for a in np.linspace(.02, math.pi - .02, 6) for b in np.arange(8) * math.pi / 4]; F = [(j * 8 + i, (j + 1) * 8 + i, (j + 1) * 8 + (i + 1) % 8, j * 8 + (i + 1) % 8) for j in range(5) for i in range(8)]; return unseen(c, V, F, color, power / (4 * math.pi ** 2 * r * r))
    if kind == 'AREA' and to:
        d = np.array([*wf(to[0], to[1]), to[2]]) - p; d /= np.linalg.norm(d); u = np.cross(d, [0, 0, 1.]); u /= np.linalg.norm(u); v = np.cross(u, d); w, h = size; return unseen(c, [p + u * a * w / 2 + v * b * h / 2 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(3, 2, 1, 0)] if np.cross(u, v) @ d < 0 else [(0, 1, 2, 3)], color, power / (math.pi * w * h))
    l = bpy.data.lights.new('lamp', kind); l.energy = power; l.color = color
    if kind == 'SPOT': l.spot_size = math.radians(spot); l.spot_blend = .7; l.shadow_soft_size = size
    else: l.shape = 'RECTANGLE'; l.size, l.size_y = size
    o = bpy.data.objects.new('lamp', l); col(c).objects.link(o); o.location = p; return o
def glow(name, c, V, F, color, power):
    m = bpy.data.materials.get('r ' + name) or paint('r ' + name, '#ffffff', .5, glow=color, glow_power=power); o = mesh(name, V, F, m, c, smooth=True); return o
def ball(name, c, x, y, z, r, color, power, sz=1.):
    p = Piece(name, c, x, y, z); m = paint('r ' + name, '#fff2dc', .5, glow=color, glow_power=power); p.lathe([(r * math.sin(a), -r * sz * math.cos(a)) for a in np.linspace(.01, math.pi - .01, 9)], m, 16); return p.done()
def lights(parts=None):
    """every lamp where it hangs on the night photos. Lamps on walls that are cut away give their light but show no body; pendants, bunk lamp and the copper wall glow."""
    on = lambda n: parts is None or n in parts; C1 = 1.60; E = 1.
    def spots(c, pts, z, power): [lamp(c, 'SPOT', x, y, z, power, WARM, .09, 104) for x, y in pts]
    def fill(c, x0, x1, y0, y1, z, power, color=WARM): o = lamp(c, 'AREA', (x0 + x1) / 2, (y0 + y1) / 2, z, power, color, (x1 - x0, y1 - y0)); o.data.spread = math.radians(118)        # light thrown back by the ceiling
    if on('bed1'): c = 'lit_bed1'; spots(c, [(5.35, -.3), (6.5, -.3), (5.35, -1.6), (6.5, -1.6), (5.6, -2.9), (4.4, -2.7), (3.3, -2.7)], C1, 78); fill(c, 3.2, 6.4, -2.9, -.2, C1, 95); lamp(c, 'POINT', 2.55, -2.3, .95, 14, WARM, .07)
    if on('bed2'): c = 'lit_bed2'; spots(c, [(-6.2, -.8), (-5.0, -.8), (-6.2, -2.1), (-5.0, -2.1), (-5.6, -3.1), (-4.3, -3.0), (-3.2, -3.0)], C1, 78); fill(c, -6.1, -3.2, -3.0, -.5, C1, 95); lamp(c, 'POINT', -2.62, -2.38, .95, 14, WARM, .07)
    if on('living'):
        c = 'lit_living'; spots(c, [(-.1, -2.7), (-.1, -1.2), (-.1, .3), (-.5, 1.8), (.3, 1.8), (-.1, 3.3)], C1, 150); fill(c, -1.3, 1.3, -3.0, 4.0, C1, 130)
        for y in (-3.0, -2.0, -1.0, .9, 1.9, 2.9, 3.9): [lamp(c, 'SPOT', s * 1.98 - .03, y, .98, 12, WARM, .03, 100) for s in (-1, 1)]
        for x, y, r, nm, k in ((-1.35, .35, .15, 'amber pendant', AMBER), (1.30, .35, .15, 'amber pendant', AMBER), (1.05, 2.84, .19, 'white pendant', WARM)):
            am = nm[0] == 'a'; z = .78 if am else .62; ball(nm, c, x, y, z, r, '#ff9a3c' if am else '#ffdca6', 2.6, .62 if am else 1); lamp(c, 'POINT', x, y, z - r - .03, 26, k, .1)
    if on('bunk'): c = 'lit_bunk'; spots(c, [(-6.0, 2.9), (-3.4, 2.9), (-5.9, 4.2), (-4.9, 4.2)], C1, 88); fill(c, -6.2, -3.2, 2.5, 4.4, C1, 75); ball('bunk pendant', c, -4.9, 3.40, .95, .10, '#ffab4e', 3.5, 1.2); lamp(c, 'POINT', -4.9, 3.40, .78, 14, AMBER, .08)
    for n, s in (('bed3', -1), ('bed4', 1)):
        if not on(n): continue
        c = 'lit_' + n; z = TOP0 - .15; spots(c, [(s * 5.9, -3.3), (s * 5.1, -2.9), (s * 4.5, -3.4), (s * 5.5, -2.3), (s * 4.9, -2.1)], z, 48); fill(c, *sorted((s * 3.0, s * 6.4)), -3.5, -1.5, z, 48); lamp(c, 'AREA', s * 2.56, -2.24, -1.95, 34, (1, .88, .72), (1.2, .06), to=(s * 4.2, -2.24, -3.6)); lamp(c, 'POINT', s * 3.6, -.35, -2.4, 24, WARM, .10)
    if on('sunken'):
        c = 'lit_sunken'; m = paint('r light line', '#ffffff', .5, glow='#ffd3a2', glow_power=7); y = .415; x0, z0 = -1.83, RIM + .06; H = 2.42; B = lambda a, b, u, v: block('light line', a, b, y - .008, y, u, v, c, m)
        for i in range(4): B(x0 + 1.22 * i - .009, x0 + 1.22 * i + .009, z0, z0 + H)
        for k in range(3): B(x0, x0 + 3.66, z0 + 1.21 * k - .009, z0 + 1.21 * k + .009)
        me = mesh('copper glow', [(*wf(x0 - .06, .42), RIM), (*wf(x0 + 3.72, .42), RIM), (*wf(x0 + 3.72, .42), RIM + 2.76), (*wf(x0 - .06, .42), RIM + 2.76)], [(0, 1, 2, 3)], None, c); g = bpy.data.materials.get('r copper lit') or copper().copy(); g.name = 'r copper lit'; g.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 1.5; me.data.materials.append(g); uv = me.data.uv_layers['m']; [setattr(uv.data[i], 'uv', p) for i, p in enumerate(((0, .018), (1, .018), (1, 1), (0, 1)))]
        o = lamp(c, 'AREA', 0, .38, -3.1, 110, AMBER, (3.5, 2.3), to=(0, -3, -3.9)); [lamp(c, 'AREA', x0 + 1.22 * i + .61, .34, RIM + .05, 7, (1, .78, .50), (1.1, .04), to=(x0 + 1.22 * i + .61, -.3, RIM - .2)) for i in range(3)]; fill(c, -1.5, 1.5, -2.6, -.2, TOP0 - .1, 75); spots(c, [(-1.1, -3.4), (1.1, -3.4)], TOP0 - .1, 45); lamp(c, 'POINT', 1.98, -2.05, -2.35, 16, WARM, .05)
# ================================================================ everything
ROOMS = dict(bed1=(F1, bed1), bed2=(F1, bed2), living=(F1, living), bunk=(F1, bunk), baths1=(F1, baths1), bed3=(F0, bed3), bed4=(F0, bed4), sunken=(F0, sunken))
def build(parts=None):
    """parts: None = everything, or any of first_cut, ground_cut, lit_bed1, lit_bed2, lit_living, lit_bunk, lit_bed3, lit_bed4, lit_sunken, each on its own or together. (A room's name from ROOMS builds its storey with only that room in it.)"""
    try: import shell; shell.mats()
    except Exception as e: print('rooms: plain outer materials,', e)
    Q.clear(); Q.update(mats()); parts = [F1, F0] + ['lit_' + n for n in LIT] if parts is None else [parts] if isinstance(parts, str) else list(parts)
    for c, shell in ((F1, first_shell), (F0, ground_shell)):
        names = [n for n, (k, _) in ROOMS.items() if k == c and (c in parts or n in parts)]
        if names: shell(c); [ROOMS[n][1](c) for n in names]
    lit = [p[4:] for p in parts if p.startswith('lit_') and p[4:] in LIT]
    if lit: lights(lit)
    return parts
LIT = ('bed1', 'bed2', 'living', 'bunk', 'bed3', 'bed4', 'sunken')
