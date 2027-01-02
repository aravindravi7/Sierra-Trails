"""The outside of the villa, to scale (house metres). build(parts) makes the collections roof loft stairs first ground canopy site lit_loft lit_court lit_out.
light() is the daylight tuned to photo 0099. Textures come from shell_tex.py (tex/), colour corrections from tex/gains.json (calibrate.py)."""
import sys, os, json, math, random; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import numpy as np, kit3d as K
from kit3d import *; from parts import *; import roofgeo as G
LAYERS = ('roof', 'loft', 'stairs', 'first', 'ground', 'canopy', 'site', 'lit_loft', 'lit_court', 'lit_out')
GAIN = json.load(open(HERE + 'tex/gains.json')) if os.path.exists(HERE + 'tex/gains.json') else {}
SUN, AZ, EL, SOFT, SUNC = 2.8, 232, 42, 60, (1.0, .975, .95)                     # soft sun through thin cloud, from the south-west
HIGH, LOW, BOUNCE = (.66, .735, .83), (1.02, 1.12, 1.25), (.68, .70, .74)          # cloud overhead, bright haze low down, light thrown back by the hill (what surfaces receive)
MIRROR_SKY, MIRROR_GROUND = (.80, .86, .93), (.085, .095, .075)                  # what glass and metal reflect: cloud above, trees and grass below
def light():
    """daylight of photo 0099 (thin cloud). White walls, roof and deck come out within a few percent of the photo, see calibrate.py"""
    daylight(sun=SUN, sky=1); o = bpy.data.objects['sun']; o.data.angle = math.radians(SOFT); o.data.color = SUNC; a, e = math.radians(AZ), math.radians(EL); d = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    t = bpy.context.scene.world.node_tree; N, L = t.nodes, t.links
    if 'mirror' in N: return
    q = N.new('ShaderNodeTexCoord'); z = N.new('ShaderNodeSeparateXYZ'); k = N.new('ShaderNodeMapRange'); k.inputs[1].default_value = -1; L.new(q.outputs['Generated'], z.inputs[0]); L.new(z.outputs[2], k.inputs[0])
    def ramp(stops):
        r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position, e[1].position = stops[0][0], stops[-1][0]; e[0].color, e[1].color = (*stops[0][1], 1), (*stops[-1][1], 1)
        for p, c in stops[1:-1]: e.new(p).color = (*c, 1)
        L.new(k.outputs[0], r.inputs[0]); return r.outputs[0]
    A = N['Background']; A.inputs[1].default_value = 1; L.new(ramp([(.48, BOUNCE), (.515, LOW), (.64, LOW), (.78, HIGH)]), A.inputs[0]); B = N.new('ShaderNodeBackground'); B.name = 'mirror'; L.new(ramp([(.47, MIRROR_GROUND), (.54, MIRROR_SKY)]), B.inputs[0])
    p = N.new('ShaderNodeLightPath'); x = N.new('ShaderNodeMixShader'); L.new(p.outputs['Is Glossy Ray'], x.inputs[0]); L.new(A.outputs[0], x.inputs[1]); L.new(B.outputs[0], x.inputs[2]); L.new(x.outputs[0], N['World Output'].inputs[0])
# ------------------------------------------------------------------ materials with a measured colour correction
def surf(name, file=None, size=(1, 1), rgb='#888888', rough=.6, bump=0, metal=0, plan=None, spec=.5, turn=0, shift=(0, 0)):
    m, n, b, old = K._mat(name)
    if old: return m
    L = m.node_tree.links; g = GAIN.get(name, (1, 1, 1))
    if file:
        t = n.new('ShaderNodeTexImage'); t.image = K._image(file); k = n.new('ShaderNodeMapping'); k.inputs['Rotation'].default_value = (0, 0, turn); k.inputs['Location'].default_value = (*shift, 0)
        if plan: q = n.new('ShaderNodeNewGeometry'); L.new(q.outputs['Position'], k.inputs[0]); k.inputs['Location'].default_value = (-plan[0] / (plan[1] - plan[0]), -plan[2] / (plan[3] - plan[2]), 0); k.inputs['Scale'].default_value = (1 / (plan[1] - plan[0]), 1 / (plan[3] - plan[2]), 1); t.extension = 'EXTEND'
        else: q = n.new('ShaderNodeUVMap'); q.uv_map = 'm'; L.new(q.outputs[0], k.inputs[0]); k.inputs['Scale'].default_value = (1 / size[0], 1 / size[1], 1)
        L.new(k.outputs[0], t.inputs[0]); x = n.new('ShaderNodeVectorMath'); x.operation = 'MULTIPLY'; x.inputs[1].default_value = g; L.new(t.outputs[0], x.inputs[0]); L.new(x.outputs[0], b.inputs['Base Color']); K._bump(m, n, b, t.outputs[0], bump)
    else: c = lin(rgb); b.inputs['Base Color'].default_value = (*[min(1, c[i] * g[i]) for i in range(3)], 1)
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['Specular IOR Level'].default_value = spec; return m
PLAN = (-9.3, 9.3, -7.0, 12.0)
def mats():
    roofm = lambda n: surf(n, 'tex/roof_plan.webp', plan=PLAN, rough=.42)
    for n in ('S', 'N', 'WW', 'WE', 'AW', 'AE', 'BW', 'BE'): GAIN.setdefault('roof ' + n, (1, 1, 1)); GAIN['rib ' + n] = tuple(v * GAIN.get('rib', .5) for v in GAIN['roof ' + n])
    return dict(**{'f' + n: roofm('rib ' + n) for n in ('S', 'N', 'WW', 'WE', 'AW', 'AE', 'BW', 'BE')},S=roofm('roof S'), N=roofm('roof N'), WW=roofm('roof WW'), WE=roofm('roof WE'), AW=roofm('roof AW'), AE=roofm('roof AE'), BW=roofm('roof BW'), BE=roofm('roof BE'),
        cap=surf('ridge cap', rgb='#cfd8ea', rough=.4), gutter=surf('gutter', rgb='#f2f3f4', rough=.45), black=surf('black board', rgb='#08080a', rough=.5, spec=.35), board=surf('roof board', rgb='#dcdad4', rough=.7), steel=surf('black steel', rgb='#09090b', rough=.42, spec=.35),
        porch=surf('porch sheet', rgb='#8d8784', rough=.45), lean=surf('grey sheet', rgb='#7b8290', rough=.5), blue=surf('blue sheet', rgb='#6f93b8', rough=.42), sky=surf('skylight', rgb='#8e938c', rough=.3),
        white=surf('white wall', rgb='#f1f2f4', rough=.75), clad=surf('cladding', 'tex/cladding.webp', (2.013, 2.82), rough=.8, bump=.012), rubble=surf('rubble', 'tex/rubble.webp', (2.16, 1.48), rough=.9, bump=.03), deck=surf('deck', 'tex/deck.webp', (1.9, .89), rough=.5), tread=surf('deck steps', 'tex/deck.webp', (1.9, .89), rough=.5, turn=math.pi / 2),
        slate=surf('slate', 'tex/slate.webp', (3.93, 3.525), rough=.6), lawn=surf('lawn', 'tex/lawn.webp', (1.8, 1.2), rough=.95, bump=.03), pattern=surf('patterned tile', 'tex/pattern.webp', (.612, .612), rough=.35), border=surf('border tile', 'tex/pattern.webp', (.612, .612), rough=.35), floor=surf('loft floor', 'tex/floor.webp', (2.4, 2.4), rough=.3),
        btile=surf('balcony tile', 'tex/balcony.webp', (2.4, 1.4), rough=.42), plaster=surf('plaster', rgb='#d9d8d2', rough=.85), concrete=surf('concrete', rgb='#a19c96', rough=.85), landing=surf('landing floor', rgb='#77726f', rough=.8), kerb=surf('planter brick', 'tex/brick.webp', (1.656, .591), rough=.85, bump=.006, shift=(0, .636)), kerbdark=surf('planter brick dark', 'tex/brick.webp', (1.656, .591), rough=.7, bump=.006, shift=(0, .636)), oldwall=surf('old stone wall', 'tex/rubble.webp', (2.16, 1.48), rough=.95, bump=.03), eave=surf('sheet end', rgb='#4b3d33', rough=.9), sill=surf('sill', rgb='#c59a7a', rough=.6), navy=surf('navy sheet', rgb='#1b2233', rough=.5), stair=surf('stair tread', rgb='#8b93a4', rough=.5), bluewall=surf('blue wall', rgb='#7da3cd', rough=.8), chairwood=surf('chair wood', rgb='#8c5937', rough=.55), railwood=surf('rail wood', rgb='#c07f42', rough=.45),
        door=surf('door timber', rgb='#b06a33', rough=.45), dim=surf('dim room', rgb='#6d6a64', rough=.9), dimfloor=surf('dim floor', rgb='#4b2f20', rough=.5), plastic=surf('black plastic', rgb='#0d0e10', rough=.38, spec=.35), pvc=surf('pipe', rgb='#c9cdd0', rough=.5), table=surf('table top', rgb='#6f6a66', rough=.5), leg=surf('table leg', rgb='#3b2a20', rough=.5), slatwood=surf('slat wood', rgb='#a5713f', rough=.5), platform=surf('platform boards', 'tex/platform.webp', (2.4, 1.2), rough=.55), platedge=surf('platform edge', rgb='#7b4629', rough=.45), screed=surf('screed', 'tex/screed.webp', (3., 3.), rough=.9), walltop=surf('wall top', rgb='#e4e3df', rough=.85), fieldstone=surf('field stone', 'tex/rubble.webp', (2.16, 1.48), rough=.95, bump=.03), cement=surf('cement top', rgb='#a79f92', rough=.9), flash=surf('flashing', rgb='#9b8e86', rough=.5), earth=surf('earth', rgb='#6b5d4d', rough=.95))
# ------------------------------------------------------------------ sheets with real ribs
def cross(ring, ax, t):
    r = []; n = len(ring)
    for i in range(n):
        a, b = ring[i], ring[(i + 1) % n]
        if (a[ax] > t) != (b[ax] > t): r.append(a[1 - ax] + (b[1 - ax] - a[1 - ax]) * (t - a[ax]) / (b[ax] - a[ax]))
    return r
def spans(rings, ax, t): r = sorted(v for q in rings for v in cross(q, ax, t)); return list(zip(r[::2], r[1::2]))
RIB = ((0, 0), (.018, .03), (.045, .03), (.063, 0))
def sheet(name, f, rings, ax, phase, pitch, mat, c, rib=RIB, lift=0., flip=False, flank=None):
    """a slope z = f(x, y) inside the plan rings (even-odd), ribs along the other axis"""
    lo, hi = min(p[ax] for q in rings for p in q), max(p[ax] for q in rings for p in q); L = [(lo, 0.), (hi, 0.)]; k = math.floor((lo - phase) / pitch) - 1
    while phase + k * pitch < hi:
        for d, h in rib:
            t = phase + k * pitch + d
            if lo < t < hi: L.append((t, h))
        k += 1
    L.sort(); T = np.array([a for a, _ in L]); H = np.array([h for _, h in L])
    for q in rings:
        for p in q:
            if lo < p[ax] < hi and abs(T - p[ax]).min() > 1e-6: L.append((p[ax], float(np.interp(p[ax], T, H))))
    L.sort(); V, F, slot = [], [], []; e = 1e-3
    fx, fy = (f(1., 0.) - f(0., 0.)), (f(0., 1.) - f(0., 0.)); nn = np.array([-fx, -fy, 1]) / math.sqrt(fx * fx + fy * fy + 1)
    def P(t, s, h): x, y = (t, s) if ax == 0 else (s, t); return tuple(np.array([x, y, float(f(x, y))]) + nn * (h + lift))
    for (a, ha), (b, hb) in zip(L[:-1], L[1:]):
        if b - a < 2e-5: continue
        g = min(1e-5, (b - a) / 4); A, B = spans(rings, ax, a + g), spans(rings, ax, b - g)
        for (a0, a1), (b0, b1) in zip(A, B):
            if a1 - a0 < 1e-3 and b1 - b0 < 1e-3: continue
            k = len(V); V += [P(a, a0, ha), P(b, b0, hb), P(b, b1, hb), P(a, a1, ha)]; F.append((k, k + 1, k + 2, k + 3) if (ax == 0) != flip else (k + 3, k + 2, k + 1, k)); slot.append(abs(hb - ha) / (b - a) > .8)
    o = mesh(name, V, F, mat, c)
    if flank: o.data.materials.append(flank); [setattr(p, 'material_index', 1) for p, s in zip(o.data.polygons, slot) if s]
    return o
def strip(name, pts, down, out, mat, c, top=0.):
    """board along points: hangs 'down' metres, 'out' thick (house xy direction vector)"""
    V, F = [], []; o = Vector((*out, 0))
    for p, q in zip(pts[:-1], pts[1:]):
        k = len(V); p, q = Vector(p), Vector(q); u = Vector((0, 0, top)); w = Vector((0, 0, down))
        for a in (p, q): V += [a + u, a + u + o, a - w + o, a - w]
        F += [(k, k + 4, k + 5, k + 1), (k + 1, k + 5, k + 6, k + 2), (k + 2, k + 6, k + 7, k + 3), (k + 3, k + 7, k + 4, k), (k, k + 1, k + 2, k + 3), (k + 7, k + 6, k + 5, k + 4)]
    return mesh(name, V, F, mat, c)
def gutter(name, a, b, out, mat, c, w=.13, h=.10, tuck=.08):
    """white gutter from a to b (top inner edge), 'out' = level direction away from the roof"""
    a, b, o = Vector(a), Vector(b), Vector((*out, 0)).normalized(); a, b = a - o * tuck, b - o * tuck; d = (b - a).normalized(); prof = [(0, 0), (.012, -h), (w * .72, -h), (w * .8, -h * .55), (w, -h * .45), (w, 0), (w - .014, 0), (w - .02, -h * .4), (w * .72, -h * .5), (w * .66, -h + .012), (.024, -h + .012), (.012, 0)]
    V = [p + o * x + Vector((0, 0, z)) for p in (a, b) for x, z in prof]; n = len(prof); F = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]; m = mesh(name, V, F, mat, c)
    for p in (a, b): mesh(name + ' end', [p + o * x + Vector((0, 0, z)) for x, z in prof[:6]], [tuple(range(6))], mat, c)
    L = (b - a).length
    for i in range(1, int(L / .6)): q = a.lerp(b, i * .6 / L); mesh(name + ' clip', [q + o * (w + .003) + d * s + Vector((0, 0, z)) for s, z in ((-.012, .004), (.012, .004), (.012, -h * .46), (-.012, -h * .46))], [(0, 1, 2, 3)], MAT['cap'], c)
    return m
# ------------------------------------------------------------------ roof
hx = {}
def roof_plan():
    """plan rings of all sheets, with their valleys worked out from the slopes"""
    ra = float(G.ridge(G.zAW, G.zAE, np.array(-3.))); rb = float(G.ridge(G.zBW, G.zBE, np.array(-3.))); rw = float(G.ridge(G.zWW, G.zWE, np.array(6.))); rx = lambda f, g, y: float(G.ridge(f, g, np.array(float(y))))      # the ridges run a little askew: their true x at the front and back end
    raF, raB, rbF, rbB, rwN = rx(G.zAW, G.zAE, G.A[1]), rx(G.zAW, G.zAE, -.3), rx(G.zBW, G.zBE, G.B[1]), rx(G.zBW, G.zBE, -.3), rx(G.zWW, G.zWE, G.WN[1])
    def val(f, x, y0, y1, g=G.zS):        # y where slope f meets the main slope at a given x
        for _ in range(50): m = (y0 + y1) / 2; (y0, y1) = (m, y1) if (g(x, m) - f(x, m)) * (1 if g is G.zS else -1) < 0 else (y0, m)
        return (y0 + y1) / 2
    yA, yB = val(G.zAW, raB, -3, 0), val(G.zBW, rbB, -3, 0); yW = val(G.zWW, rw, 0, 5, G.zN); v = lambda f, x: val(f, x, -6, 0); w = lambda f, x: val(f, x, 0, 7, G.zN)
    A, AW, AE, B, BW, BE = G.A, G.AW, G.AE, G.B, G.BW, G.BE; c0, c1, c2, c3 = CHEEK; ys = SILL_Y; XC = (-2.95, 6.42)
    return dict(ra=ra, rb=rb, rw=rw, yA=yA, yB=yB, yW=yW, raF=raF, raB=raB, rbF=rbF, rbB=rbB, rwN=rwN, AW=[(raF, A[1]), (raB, yA), (AW[0], v(G.zAW, AW[0])), AW], AE=[(raF, A[1]), AE, (AE[0], v(G.zAE, AE[0])), (raB, yA)], BW=[(rbF, B[1]), (rbB, yB), (BW[0], v(G.zBW, BW[0])), BW], BE=[(rbF, B[1]), BE, (BE[0], v(G.zBE, BE[0])), (rbB, yB)],
        hA=[(raB, yA), (c0, v(G.zAW, c0)), (c0, ys), (c1, ys), (c1, v(G.zAE, c1))], hB=[(rbB, yB), (c2, v(G.zBW, c2)), (c2, ys), (c3, ys), (c3, v(G.zBE, c3))],
        WW=[(rw, yW), (rwN, G.WN[1]), G.WWN, (G.WWN[0], 6.30)], WE=[(rw, yW), (6.60, 6.40), G.WEN, (rwN, G.WN[1])], hN=[(rw, yW), (-2.977, 6.30), (-2.977, 6.5), (6.60, 6.5), (6.60, 6.40)])
CHEEK = (-5.60, -1.17, .60, 5.02); SILL_Y = -5.235
WINDOW = [(-.86, -4.93), (.33, -4.95), (.33, -3.55), (-.86, -3.55)]      # glass pane lying in the main slope between the two dormers
def build_roof(c='roof'):
    m = MAT; R = roof_plan(); glassy = WINDOW
    S = [[G.RW, G.SW, G.SE, G.RE], R['hA'], R['hB'], glassy]; N = [[G.RW, G.RE, G.NE, G.NW], R['hN']]; sky = [(2.94, 4.95), (4.545, 4.90), (4.545, 9.62), (2.94, 9.69)]
    sheets = dict(S=(G.zS, S, 0, .129 - .0235, .2493), N=(G.zN, N, 0, .02, .2493), WW=(G.zWW, [R['WW']], 1, 2.613 - .02, .2477), WE=(G.zWE, [R['WE'], sky], 1, 2.60, .2477), AW=(G.zAW, [R['AW']], 1, -.951 - .02, .2506), AE=(G.zAE, [R['AE']], 1, -.951, .2506), BW=(G.zBW, [R['BW']], 1, -.969 - .02, .2498), BE=(G.zBE, [R['BE']], 1, -.969, .2498))
    for n, (f, rings, ax, ph, pi) in sheets.items():
        sheet('sheet ' + n, f, rings, ax, ph, pi, m[n], c, flank=m['f' + n])
        sheet('boards ' + n, f, rings, ax, ph, 1.0, m['board'], c, rib=((0, 0), (.006, .006), (.012, 0)), lift=-.075, flip=True)
        # purlins: level bars under the boards
        ends = [p for q in rings[:1] for p in q]; lo, hi = min(p[1 - ax] for p in ends), max(p[1 - ax] for p in ends); mid = {'S': -.045, 'N': .045}.get(n, None)
        ks = [(-.05 - .577 * i) if n == 'S' else (.05 + .577 * i) for i in range(1, 11)] if n in 'SN' else [(R['rw'] if n[0] == 'W' else R['ra'] if n[0] == 'A' else R['rb']) + (-1 if n[1] == 'W' else 1) * (.05 + .577 * i) for i in range(1, 9)]
        for t in ks:
            if lo + .05 < t < hi - .05:
                for a, b in spans(rings, 1 - ax, t):
                    p = [(a, t), (b, t)] if ax == 0 else [(t, a), (t, b)]; tube('purlin ' + n, [(x, y, float(f(x, y)) - .145) for x, y in p], (.022, .035), m['steel'], c, True)
    # skylight in the wing's east slope
    zk = lambda x, y, d=.02: (x, y, float(G.zWE(x, y)) + d); poly('skylight', [zk(*p) for p in sky], m['sky'], c)
    for t in (0, .25, .5, .75, 1): y0 = sky[0][1] + (sky[3][1] - sky[0][1]) * t; tube('skylight bar', [zk(2.94, y0, .03), zk(4.545, y0, .03)], (.012 if t in (.25, .5, .75) else .05, .012), m['cap'], c, True)
    for x in (2.94, 3.74, 4.545): tube('skylight bar', [zk(x, 4.93, .03), zk(x, 9.65, .03)], (.05, .012), m['cap'], c, True)
    fl_ = [(.345, -5.0), (.575, -5.0), (.575, -3.75), (.345, -3.75)]; poly('flashing', [(x, y, float(G.zS(x, y)) + .036) for x, y in fl_], m['flash'], c)
    # ridge caps
    def cap(name, a, b, f, g, side, w=.26, axis='x'):
        V = []; off = .030
        for p in (a, b):
            for s, h in ((-w, 0), (-.05, 0), (0, .016), (.05, 0), (w, 0)):
                x, y = (p[0], p[1] + s) if axis == 'x' else (p[0] + s, p[1]); q = f if s < 0 else g if s > 0 else None; z = float(q(x, y)) if q else float(f(p[0], p[1])) - .02; V.append((x, y, z + off + h))
        o = mesh(name, V, [(i, i + 1, i + 6, i + 5) if axis == 'x' else (i + 5, i + 6, i + 1, i) for i in range(4)], m['cap'], c); s = o.modifiers.new('t', 'SOLIDIFY'); s.thickness = .012; s.offset = -1
    cap('ridge main', (-9.0, .03), (8.99, -.05), G.zS, G.zN, 0); cap('ridge A', (R['raF'], G.A[1]), (R['raB'], R['yA'] - .1), G.zAW, G.zAE, 0, .25, 'y'); cap('ridge B', (R['rbF'], G.B[1]), (R['rbB'], R['yB'] - .1), G.zBW, G.zBE, 0, .25, 'y'); cap('ridge wing', (R['rwN'], G.WN[1]), (R['rw'], R['yW'] + .1), G.zWW, G.zWE, 0, .28, 'y')
    # black edge boards: outer board at the sheet edge, and the steel rafter a little further in
    def edge(name, a, b, f, inn, down=.2):
        q = lambda p, d=0.: (p[0] - inn[0] * .008, p[1] - inn[1] * .008, float(f(*p)) + d); strip(name, [q(a), q(b)], down, (inn[0] * .035, inn[1] * .035), m['black'], c, top=.046)
        a2, b2 = [(p[0] + inn[0] * .34, p[1] + inn[1] * .34) for p in (a, b)]; strip(name + ' inner', [q(a2, -.10), q(b2, -.10)], .11, (inn[0] * .05, inn[1] * .05), m['steel'], c)
    edge('edge WS', G.RW, G.SW, G.zS, (1, 0)); edge('edge WN', G.RW, G.NW, G.zN, (1, 0)); edge('edge ES', G.RE, G.SE, G.zS, (-1, 0)); edge('edge EN', G.RE, G.NE, G.zN, (-1, 0))
    for n, f, a, b in (('AW', G.zAW, (R['raF'], G.A[1]), G.AW), ('AE', G.zAE, (R['raF'], G.A[1]), G.AE), ('BW', G.zBW, (R['rbF'], G.B[1]), G.BW), ('BE', G.zBE, (R['rbF'], G.B[1]), G.BE)): edge('edge ' + n, a, b, f, (0, 1), .17)
    for n, f, b in (('WW', G.zWW, G.WWN), ('WE', G.zWE, G.WEN)): edge('edge ' + n, (R['rwN'], G.WN[1]), b, f, (0, -1), .17)
    tube('apex W', [(-9.0, .03, 7.20), (-9.0, .03, 7.33)], .018, m['black'], c, True)
    for x, y in ((R['raF'], G.A[1]), (R['rbF'], G.B[1])): tube('apex', [(x, y, 6.80), (x, y, 7.01)], (.03, .02), m['black'], c, True)
    # gutters
    z = lambda f, p, d=.015: (p[0], p[1], float(f(*p)) + d); u = lambda p, dx=0, dy=0: (p[0] + dx, p[1] + dy)
    for f, a, b, o in ((G.zS, G.SW, G.SE, (0, -1)), (G.zWW, G.WWN, (-2.977, 6.33), (-1, 0)), (G.zAW, G.AW, R['AW'][2], (-1, 0)), (G.zBW, G.BW, R['BW'][2], (-1, 0)), (G.zAE, G.AE, R['AE'][2], (1, 0)), (G.zBE, G.BE, R['BE'][2], (1, 0))): strip('sheet end', [(a[0] + o[0] * .004, a[1] + o[1] * .004, float(f(*a)) + .012), (b[0] + o[0] * .004, b[1] + o[1] * .004, float(f(*b)) + .012)], .07, (o[0] * .006, o[1] * .006), m['eave'], c)
    gutter('gutter front', z(G.zS, u(G.SW, 0, -.012), -.03), z(G.zS, u(G.SE, 0, -.012), -.03), (0, -1), m['gutter'], c); gutter('gutter back', z(G.zN, u(G.NW, 0, -.03)), z(G.zN, (-2.98, 6.32 - .03)), (0, 1), m['gutter'], c)
    gutter('gutter wing W', z(G.zWW, (-2.99, 6.36), -.03), z(G.zWW, (-2.99, 9.80), -.03), (-1, 0), m['gutter'], c, tuck=.06); gutter('gutter wing E', z(G.zWE, (6.60, 6.5)), z(G.zWE, (6.60, 9.79)), (1, 0), m['gutter'], c)
    for n, f, e, r, s in (('AW', G.zAW, G.AW, R['AW'][2], -1), ('AE', G.zAE, G.AE, R['AE'][2], 1), ('BW', G.zBW, G.BW, R['BW'][2], -1), ('BE', G.zBE, G.BE, R['BE'][2], 1)):
        gutter('gutter ' + n, z(f, (e[0] + s * .012, e[1] + .0), -.03), z(f, (e[0] + s * .012, r[1] - .04), -.03), (s, 0), m['gutter'], c, .12, .105, .045); p = Vector(z(f, (e[0] + s * .045, e[1] + .12))); tube('outlet', [p + Vector((0, 0, -.11)), p + Vector((0, 0, -.19))], .052, m['gutter'], c, sides=12)
    tube('outlet', [(-2.99, 9.66, 1.08), (-2.99, 9.66, .99)], .055, m['gutter'], c, sides=12)
    porch(c)
PORCH = dict(r0=(-9.26, 1.56), r1=(-7.19, 1.52), s0=(-8.72, -.035), s1=(-7.19, 0.0), n0=(-8.60, 3.09), n1=(-7.40, 3.09))
def zPS(x, y): return 5.045 + .955 * (y - 1.55)
def zPN(x, y): return 5.045 - .985 * (y - 1.55)
def porch(c):
    """the small roof over the loft's west door"""
    P, m = PORCH, MAT; rs, rn = [P['r0'], P['s0'], P['s1'], P['r1']], [P['r0'], P['r1'], P['n1'], P['n0']]
    for n, f, r in (('S', zPS, rs), ('N', zPN, rn)): sheet('porch ' + n, f, [r], 0, -8.955, .238, m['porch'], c, rib=((0, 0), (.014, .026), (.05, .026), (.064, 0))); sheet('porch under ' + n, f, [r], 0, -8.955, 1.0, m['dim'], c, rib=(), lift=-.03, flip=True)
    q = lambda f, p, d=0.: (p[0], p[1], float(f(*p)) + d)
    for f, b in ((zPS, P['s0']), (zPN, P['n0'])): strip('porch edge', [q(f, P['r0'], .0), q(f, b, .0)], .15, (.035, 0), m['black'], c, top=.03); strip('porch rafter', [q(f, (P['r0'][0] + .5, P['r0'][1]), -.05), q(f, (b[0] + .35, b[1]), -.05)], .07, (.05, 0), m['steel'], c)
    V = []
    for x in (P['r0'][0], P['r1'][0]):
        for s, h in ((-.23, 0), (-.04, 0), (0, .02), (.04, 0), (.23, 0)): y = 1.55 + s; V.append((x, y, (zPS(x, y) if s <= 0 else zPN(x, y)) + .03 + h - (.015 if s == 0 else 0)))
    o = mesh('porch ridge', V, [(i, i + 1, i + 6, i + 5) for i in range(4)], m['porch'], c); k = o.modifiers.new('t', 'SOLIDIFY'); k.thickness = .01; k.offset = -1
def valley(f, x):
    """y where a dormer slope f meets the main slope at x"""
    lo, hi = -6., 0.
    for _ in range(40): m = (lo + hi) / 2; lo, hi = (m, hi) if G.zS(x, m) < f(x, m) else (lo, m)
    return (lo + hi) / 2
# ------------------------------------------------------------------ loft
GW = lambda y: (-7.215 + .032 * y, y); GE = lambda y: (7.20 + .032 * y, y)          # the two glass gables in plan
FRAMES = (-5.72, -4.56, -3.40, -2.20, -1.0, .10, 1.60, 3.04, 4.13, 5.20)                                     # steel frames of the loft
LAMPS = (-5.72, -3.40, -1.0, 3.04, 5.20); LF = 1.90; from plan import FIRST, COURT, GROUND, LANDING_E
def under(x, y, d=.16):
    """underside of the main roof at a plan place"""
    return float(G.zS(x, y) if y < 0 else G.zN(x, y)) - d
def gable(name, P, ys, zs, door, c, sash=()):
    """glass gable on the line P(y): uprights at ys, level bars at zs; door = (y0, y1, top, middle)"""
    m = MAT['steel']; n = len(ys)
    def lim(z, d=.17):   # where the slopes cut a level line
        a = (z - 7.27 + d) / .985; b = (7.26 - d - z) / .9595; return a, b
    y0, y1 = lim(LF + .03); ap = 7.255 - .17
    tube(name + ' base', [(*P(y0), LF + .035), (*P(y1), LF + .035)], (.03, .05), m, c, True); top = [(*P(y0), LF + .03), (*P(.0), ap), (*P(y1), LF + .03)]; tube(name + ' slope', top, (.035, .055), m, c, True)
    for y in ys:
        t = under(0, y, .19); a = LF + .05
        if t - a > .08: tube(name + ' upright', [(*P(y), a), (*P(y), t)], (.022, .028), m, c, True)
    for z, r in zs: a, b = lim(z); tube(name + ' level', [(*P(a + .02), z), (*P(b - .02), z)], (.03, r), m, c, True)
    mesh(name + ' glass', top, [(0, 1, 2)], M('glass'), c)
    a, b, zt, mid = door; k = .035
    for y in (a, b): tube(name + ' door post', [(*P(y), LF + .05), (*P(y), zt)], (.045, .04), m, c, True)
    for y in (a + .07, b - .07, mid - .035, mid + .035): tube(name + ' door', [(*P(y), LF + .09), (*P(y), zt - .07)], (.03, .028), m, c, True)
    for z in (LF + .11, zt - .08): tube(name + ' door', [(*P(a + .05), z), (*P(b - .05), z)], (.03, .035), m, c, True)
    tube(name + ' door head', [(*P(a), zt), (*P(b), zt)], (.045, .04), m, c, True)
    for (a, b, z0, z1) in sash: q = [(*P(a), z0), (*P(b), z0), (*P(b), z1), (*P(a), z1), (*P(a), z0)]; tube(name + ' sash', q, (.035, .03), m, c, True)
def dormer_front(x0, x1, ridge, ups, rails, zl, c, fw, fe):
    """open front with glass railing, and the glazed triangle over it. ups = uprights over the beam, rails = railing posts"""
    m = MAT['steel']; y = SILL_Y + .03; d = .15; top = lambda x: float((fw if x < ridge else fe)(x, y)) - d; zb = float(G.zS(0, y)) - .03
    for x in (x0 + .045, x1 - .045): tube('dormer post', [(x, y, zb), (x, y, top(x))], (.05, .045), m, c, True)
    tube('dormer beam', [(x0, y, 4.515), (x1, y, 4.515)], (.045, .05), m, c, True)
    a, b = [float(np.interp(0, [top(x) - 4.5 for x in xs][::1], xs)) for xs in (np.linspace(x0 - .9, ridge, 40), np.linspace(x1 + .9, ridge, 40))]
    tri = [(a, y, 4.5), (ridge, y, top(ridge) - .02), (b, y, 4.5)]; tube('dormer slope bar', tri, (.03, .045), m, c, True); mesh('dormer glass', tri, [(0, 1, 2)], M('glass'), c); tube('dormer beam end', [tri[0], (x0, y, 4.5)], (.04, .04), m, c, True); tube('dormer beam end', [tri[2], (x1, y, 4.5)], (.04, .04), m, c, True)
    for x in ups: tube('dormer bar', [(x, y, 4.5), (x, y, top(x) - .03)], (.02, .026), m, c, True)
    xs = [a + (b - a) * i / 200 for i in range(201)]; q = [x for x in xs if top(x) > zl + .03]; tube('dormer level', [(q[0], y, zl), (q[-1], y, zl)], (.024, .024), m, c, True)
    for z, r in ((3.09, .036), (2.93, .036), (2.31, .036)): tube('dormer rail', [(x0 + .05, y, z), (x1 - .05, y, z)], (.035, r), m, c, True)
    for x in rails: tube('dormer rail post', [(x, y, zb), (x, y, 3.09)], (.045, .03), m, c, True)
    e = [x0 + .08] + list(rails) + [x1 - .08]
    for p, q in zip(e[:-1], e[1:]): mesh('railing glass', [(p + .03, y, 2.34), (q - .03, y, 2.34), (q - .03, y, 2.90), (p + .03, y, 2.90)], [(0, 1, 2, 3)], M('glass'), c)
    obox('dormer sill', (x0, SILL_Y - .03), (x1, SILL_Y - .03), 0, .10, zb - .01, zb + .016, MAT['sill'], c)
def cheek(x, c, f):
    """glass triangle at the side of a dormer"""
    m = MAT['steel']; y0 = SILL_Y + .03; sl = lambda y: float(G.zS(x, y)) + .03; zt = float(f(x, -4.)) - .15; y1 = (zt - 7.27 - .03) / (.975 - .00178 * x); T = lambda y: float(f(x, y)) - .15
    tri = [(x, y0, sl(y0)), (x, y0, T(y0)), (x, y1, T(y1))]; mesh('cheek glass', tri, [(0, 1, 2)], M('glass'), c); tube('cheek foot', [tri[0], tri[2]], (.03, .04), m, c, True); tube('cheek head', [tri[1], tri[2]], (.03, .03), m, c, True)
    for z in (3.66, 2.86): y = (z - .03 - 7.27) / (.975 - .00178 * x); tube('cheek level', [(x, y0, z), (x, y, z)], (.02, .024), m, c, True)
    tube('cheek upright', [(x, -4.33, sl(-4.33)), (x, -4.33, T(-4.33))], (.02, .024), m, c, True)
def chair(name, x, y, z, turn, c='loft'):
    """black plastic armchair, front towards -y when turn = 0"""
    t = math.radians(turn); R = lambda a, b, h: (x + a * math.cos(t) - b * math.sin(t), y + a * math.sin(t) + b * math.cos(t), z + h); m = MAT['plastic']
    def slab(p, w, th): tube(name, [R(*p[0]), R(*p[1])], (w / 2, th / 2), m, c, True)
    seat = [R(a, b, h) for a, b, h in ((-.23, -.22, .43), (.23, -.22, .43), (.21, .2, .40), (-.21, .2, .40))]; o = mesh(name + ' seat', seat, [(0, 1, 2, 3)], m, c); k = o.modifiers.new('t', 'SOLIDIFY'); k.thickness = .03
    back = [R(a, b, h) for a, b, h in ((-.2, .2, .42), (.2, .2, .42), (.215, .32, .78), (.15, .345, .87), (-.15, .345, .87), (-.215, .32, .78))]; o = mesh(name + ' back', back, [tuple(range(6))], m, c); k = o.modifiers.new('t', 'SOLIDIFY'); k.thickness = .025
    for s in (-1, 1):
        slab(((s * .24, -.20, .42), (s * .29, -.27, 0)), .055, .03); slab(((s * .22, .2, .42), (s * .26, .3, 0)), .055, .03); slab(((s * .27, -.25, .64), (s * .25, .27, .64)), .06, .025); slab(((s * .24, -.21, .42), (s * .275, -.22, .64)), .045, .03)
def table(x0, x1, y0, y1, z, c):
    h = .75; box('table top', x0, x1, y0, y1, z + h - .035, z + h, MAT['table'], c, turn=False)
    for a in (x0 + .09, x1 - .09):
        for b in (y0 + .09, y1 - .09): tube('table leg', [(a, b, z), (a, b, z + h - .03)], .035, MAT['leg'], c, True)
    for a in (x0 + .09, x1 - .09): tube('table bar', [(a, y0 + .09, z + .2), (a, y1 - .09, z + .2)], (.02, .03), MAT['leg'], c, True)
    for b in (y0 + .09, y1 - .09): tube('table bar', [(x0 + .09, b, z + h - .09), (x1 - .09, b, z + h - .09)], (.015, .05), MAT['leg'], c, True)
BOX = (-5.25, -2.63, .66, 3.06, 4.33)      # washroom x0 x1 y0 y1 top
def build_loft(c='loft'):
    m = MAT; st = m['steel']; gw = lambda y, d=0.: (GW(y)[0] + d, y); ge = lambda y, d=0.: (GE(y)[0] + d, y)
    # floor slab: white soffit, black steel edge on the east and round the wing, white edge on the west
    out = [gw(-5.38, -.02), ge(-5.38, .05), ge(5.30, .05), (5.62, 5.30), (5.62, 9.60), (-2.02, 9.60), (-2.02, 5.44), gw(5.44, -.02)]; prism('loft slab', out, 1.72, LF - .012, m['white'], c, turn=False)
    fl = [gw(-5.40), ge(-5.40), ge(5.48), gw(5.48)]; prism('loft floor', fl, LF - .012, LF, m['floor'], c, turn=False)
    # raised timber platform over the courtyard: red-brown boards, 13 cm above the tiles, thick timber edge (06457, 06458, 0190, 0191)
    prism('platform', [(-1.93, 5.22), (5.55, 5.22), (5.58, 9.54), (-1.96, 9.54)], LF - .01, LF + .125, m['platform'], c, turn=False); obox('platform edge', (-1.95, 5.215), (5.57, 5.215), -.035, .02, LF, LF + .135, m['platedge'], c)
    prism('border S', [gw(-5.39, .01), ge(-5.39, -.01), ge(-3.79, -.01), gw(-3.79, .01)], LF, LF + .003, m['border'], c, turn=False); prism('border E', [ge(-3.79, -.62), ge(-3.79, -.01), ge(5.2, -.01), ge(5.2, -.62)], LF, LF + .003, m['border'], c, turn=False)
    obox('edge E', ge(-5.30, .05), ge(5.32, .05), -.02, .05, 1.77, 1.925, st, c); obox('edge wing N', (5.62, 9.60), (-2.02, 9.60), -.02, .05, 1.72, 1.91, st, c); obox('edge wing W', (-2.02, 9.60), (-2.02, 5.5), -.02, .05, 1.72, 1.91, st, c); obox('edge wing E', (5.62, 5.5), (5.62, 9.60), -.02, .05, 1.72, 1.91, st, c)
    # gables
    gable('west', GW, [-3.89, -3.11, -2.33, -1.55, -.765, .02, 2.61, 3.39, 4.20, 4.99], [(2.70, .028), (3.475, .028), (4.26, .028), (5.055, .03), (5.89, .055)], (.77, 1.83, 4.12, 1.31), c, sash=[(-2.38, -3.06, 2.74, 3.43)])
    for y in (.77, 1.83): tube('west upright', [(*GW(y), 4.1), (*GW(y), under(0, y, .19))], (.022, .028), st, c, True)
    gable('east', GE, [-4.47, -3.70, -2.925, -2.145, -1.365, .48, 1.29, 2.07, 2.86, 3.645, 4.43], [(2.75, .026), (3.525, .026), (4.30, .028), (5.08, .03), (5.90, .055)], (-.58, .48, 4.07, -.05), c)
    for y in (-.58,): tube('east upright', [(*GE(y), 4.0), (*GE(y), 5.9)], (.022, .028), st, c, True)
    tube('east upright', [(*GE(-.04), 5.9), (*GE(-.04), 7.02)], (.022, .028), st, c, True)
    # dormers
    R = roof_plan(); dormer_front(CHEEK[0], CHEEK[1], float(G.ridge(G.zAW, G.zAE, np.array(-5.2))), (-4.95, -4.17, -3.39, -2.60, -1.83), (-4.47, -3.38, -2.29), 5.30, c, G.zAW, G.zAE); dormer_front(CHEEK[2], CHEEK[3], float(G.ridge(G.zBW, G.zBE, np.array(-5.2))), (1.25, 2.04, 2.82, 3.60, 4.38), (1.73, 2.82, 3.91), 5.28, c, G.zBW, G.zBE)
    for x, f in zip(CHEEK, (G.zAW, G.zAE, G.zBW, G.zBE)): cheek(x + (.03 if x in CHEEK[::2] else -.03), c, f)
    # glass pane in the slope between the dormers
    w = [(x, y, float(G.zS(x, y)) + .02) for x, y in WINDOW]; mesh('roof window', w, [(0, 1, 2, 3)], M('glass'), c); tube('roof window frame', w + w[:1], (.03, .03), st, c, True)
    # steel frames: rafters, ties, ridge
    hol = [R['hA'], R['hB']]
    def rafter(x, y0, y1, r=(.03, .055)):
        tube('rafter', [(x, y0, under(x, y0, .235)), (x, y1, under(x, y1, .235))], r, st, c, True)
    inA, inB = (CHEEK[0], CHEEK[1]), (CHEEK[2], CHEEK[3])
    for x in FRAMES:
        f = (G.zAW if x < R['ra'] else G.zAE) if inA[0] < x < inA[1] else (G.zBW if x < R['rb'] else G.zBE) if inB[0] < x < inB[1] else None; ys = -5.25 if f is None else valley(f, x)
        if ys < -.35: rafter(x, -.02, ys)
        yn = 5.40 if not -2.9 < x < 6.5 else min(5.40, float(np.interp(x, [-2.977, R['rw'], 6.60], [6.30, R['yW'], 6.40]))); rafter(x, .02, yn); z = 5.87; tube('tie', [(x, max(ys + .05, (z - 7.05) / .985), z), (x, min(yn, (7.03 - z) / .9595), z)], (.022, .034), st, c, True)
    for y in (2.77, 3.87, 4.97, 6.07, 7.17, 8.27, 9.37):          # rafters of the back wing
        for g, s_, e in ((G.zWW, -1, -2.0), (G.zWE, 1, 5.62)):
            a = R['rw'] + .02 * s_; lo = e if y > 5.4 else float(np.interp(y, [R['yW'], 5.4], [R['rw'], e])); tube('wing rafter', [(a, y, float(g(a, y)) - .235), (lo, y, float(g(lo, y)) - .235)], (.025, .045), st, c, True)
    tube('wing ridge beam', [(R['rw'], R['yW'] - .05, 5.80), (R['rw'], 9.5, 5.80)], (.04, .05), st, c, True)
    for f, g, x0, x1, xr in ((G.zAW, G.zAE, CHEEK[0], CHEEK[1], R['ra']), (G.zBW, G.zBE, CHEEK[2], CHEEK[3], R['rb'])):
        for y in (-1.45, -2.55, -3.65):                         # rafters of the dormers, down to the valley or the cheek
            for h, e, s_ in ((f, x0, 1), (g, x1, -1)):
                lo = e
                for q in np.linspace(e, xr, 60):
                    if h(q, y) >= G.zS(q, y): lo = q; break
                tube('dormer rafter', [(xr - .02 * s_, y, float(h(xr, y)) - .235), (lo, y, float(h(lo, y)) - .235)], (.022, .04), st, c, True)
    tube('ridge beam', [(-7.2, 0, 6.99), (7.2, 0, 6.99)], (.05, .06), st, c, True)
    val = lambda f, p: (p[0], p[1], float(f(*p)) - .24)
    for f, a, b in ((G.zAW, (R['ra'], R['yA']), R['hA'][1]), (G.zAE, (R['ra'], R['yA']), R['hA'][4]), (G.zBW, (R['rb'], R['yB']), R['hB'][1]), (G.zBE, (R['rb'], R['yB']), R['hB'][4]), (G.zWW, (R['rw'], R['yW']), (-2.35, 5.66)), (G.zWE, (R['rw'], R['yW']), (5.95, 5.72))): tube('valley rafter', [val(f, a), val(f, b)], (.035, .055), st, c, True)
    for f, g, x in ((G.zAW, G.zAE, R['ra']), (G.zBW, G.zBE, R['rb'])): y = R['yA'] if x < 0 else R['yB']; tube('dormer ridge beam', [(x, y, 6.76), (x, SILL_Y + .05, 6.76)], (.04, .05), st, c, True)
    # washroom box
    x0, x1, y0, y1, zt = BOX; box('washroom core', x0 + .02, x1 - .02, y0, y1, LF, zt, m['plaster'], c, turn=False); obox('washroom W', (x0, y1), (x0, y0 + .03), 0, .02, LF, zt, m['pattern'], c); obox('washroom E', (x1, y0 + .14), (x1, 2.45), 0, .02, LF, zt, m['pattern'], c); obox('washroom door', (x1, 2.49), (x1, 3.02), -.01, .03, LF + .01, 3.93, m['leg'], c); box('washroom top', x0, x1, y0 - .01, y1 + .01, zt, zt + .025, m['cement'], c, turn=False)
    clock((-2.95, y0 - .01, 3.72), c)
    # table as on photo 0190
    table(.90, 3.34, -2.36, -1.43, LF, c)
    for i, (x, y, t) in enumerate(((1.35, -2.80, 180), (2.15, -2.84, 176), (2.95, -2.80, 183), (1.40, -1.00, 2), (2.25, -.96, -4), (3.05, -1.0, 3), (3.90, -1.95, -90))): chair(f'chair {i}', x, y, LF, t, c)
    # lamps and fans on the ties
    for x in LAMPS: lampshade((x, .05, 5.25), 5.84, c)
    for x in (-4.56, .10, 4.13): fan((x, .05, 4.85), 5.84, c)
    east_balcony(c); landing(c)
    for x, y in ((5.25, 9.38), (1.2, 8.95), (-1.9, 8.62)): tube('wing post', [(x, y, .28), (x, y, 1.74)], .05, st, c, True)
def clock(p, c):
    x, y, z = p; n = 28; ring = lambda r, d: [(x + r * math.cos(a * 2 * math.pi / n), y - d, z + r * math.sin(a * 2 * math.pi / n)) for a in range(n)]
    for r, d, k in ((.20, .03, 'black plastic'), (.155, .034, 'grey sheet')): mesh('clock', ring(r, d), [tuple(range(n))], bpy.data.materials[k], c)
def lampshade(p, top, c):
    x, y, z = p; tube('lamp cord', [(x, y, top), (x, y, z + .15)], .006, MAT['steel'], c); s = paint('bamboo shade', '#c9a063', .8); V, F = [], []; n = 16
    for r, h in ((.075, .17), (.125, .02), (.125, -.06), (.085, -.17)): V += [(x + r * math.cos(i * 2 * math.pi / n), y + r * math.sin(i * 2 * math.pi / n), z + h) for i in range(n)]
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(3) for i in range(n)]; mesh('lamp shade', V, F, s, c, smooth=True)
def fan(p, top, c):
    x, y, z = p; s = MAT['plastic']; tube('fan rod', [(x, y, top), (x, y, z)], .014, s, c); tube('fan hub', [(x, y, z - .05), (x, y, z + .06)], .085, s, c, sides=14)
    for i in range(3): a = math.radians(20 + 120 * i); u = Vector((math.cos(a), math.sin(a), 0)); tube('fan blade', [Vector((x, y, z)) + u * .08, Vector((x, y, z + .01)) + u * .62], (.062, .006), s, c, True)
def east_balcony(c):
    m = MAT; st = m['steel']; a, b = (8.738, -3.053), (8.92, 2.897); w0, w1 = (7.12, -3.0), (7.31, 2.95); out = [w0, a, b, w1]; prism('balcony E slab', out, 1.845, 1.945, m['concrete'], c, turn=False)
    for p, q in ((a, b), (w0, a), (b, w1)): obox('balcony E edge', p, q, -.012, .03, 1.83, 1.935, st, c)
    at_ = lambda p, q, t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t); i = .05; A, B = (a[0] - i, a[1] + i), (b[0] - i, b[1] - i); W0, W1 = (w0[0] + .2, w0[1] + .03), (w1[0] + .1, w1[1] - .05); h = 2.90
    posts = [at_(A, B, t) for t in np.linspace(.05, .95, 6)] + [at_(W0, A, t) for t in (.1, .55, .9)] + [at_(W1, B, t) for t in (.1, .55, .9)]
    for p in posts: tube('balcony E post', [(*p, 1.93), (*p, h)], .022, st, c, True)
    ring = [W0, A, B, W1]; tube('balcony E rail', [(*p, h) for p in ring], (.03, .022), st, c, True)
    for k in range(6): tube('balcony E wire', [(*p, 2.05 + .14 * k) for p in ring], .007, st, c, sides=5)
    for y in (-2.8, -1.2, .0, 1.5, 2.7): tube('balcony E bracket', [(7.25 + .032 * y, y, 1.79), (8.6, y, 1.79)], (.03, .035), st, c, True); tube('balcony E strut', [(7.25 + .03 * y, y, 1.3), (8.1, y, 1.78)], (.025, .025), st, c, True)
def landing(c):
    """concrete landing outside the west door, its black front beam, the two posts that carry the small roof"""
    m = MAT; y0, y1 = .58, 2.70; xw = lambda y: -7.24 + .046 * y; xf = -8.36; z = 1.60
    prism('landing', [(xf, y0), (xw(y0), y0), (xw(y1), y1), (xf, y1)], 1.27, z - .006, m['white'], c, turn=False); prism('landing top', [(xf + .01, y0 + .01), (xw(y0), y0 + .01), (xw(y1), y1 - .01), (xf + .01, y1 - .01)], z - .006, z, m['landing'], c, turn=False)
    prism('landing kerb N', [(xf, y1 - .11), (xw(y1), y1 - .11), (xw(y1), y1), (xf, y1)], 1.27, 1.79, m['white'], c, turn=False); prism('landing step', [(-7.47, y0 + .02), (xw(y0), y0 + .02), (xw(y1), y1 - .1), (-7.40, y1 - .1)], z, 1.82, m['landing'], c, turn=False)
    V = [(x, y, z_) for x, zt in ((xf - .02, 1.76), (-7.22, 1.885)) for y in (y0 - .07, y0 + .07) for z_ in (1.24, zt)]; mesh('landing side wall', V, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (1, 5, 7, 3), (0, 2, 6, 4)], m['white'], c)
    tube('landing beam', [(xf - .05, .52, 1.535), (xf - .05, 2.62, 1.535)], (.035, .05), m['steel'], c, True)
    for y, zt in ((2.43, zPN(0, 2.43) - .13), (.72, zPS(0, .72) - .13)): tube('porch post', [(-8.60, y, 1.30), (-8.60, y, zt)], (.04, .04), m['steel'], c, True)
    tube('porch beam', [(-8.60, 2.43, 4.03), (-7.20, 2.43, 4.03)], (.03, .035), m['steel'], c, True); tube('porch beam', [(-8.60, .72, 4.03), (-7.20, .72, 4.03)], (.03, .035), m['steel'], c, True); tube('porch beam', [(-8.60, 2.43, 4.06), (-8.60, .72, 4.06)], (.03, .035), m['steel'], c, True)
    for a, b in ((2.43, 1.90), (.72, .84)): tube('landing bar', [(-8.58, a, 2.42), (-8.44, b, 2.42)], (.016, .02), m['steel'], c, True)
# ------------------------------------------------------------------ stairs
def build_stairs(c='stairs'):
    m = MAT; st = m['steel']; yN, yS = 1.965, .945; n = 16; x0, dx, z0, dz = -12.90, .2865, -.985, .1575
    for i in range(n): x, z = x0 + dx * i, z0 + dz * i; mesh('tread', [(x + a, y, z + h) for h in (-.045, 0) for a, y in ((-.15, yS + .03), (.15, yS + .03), (.15, yN - .03), (-.15, yN - .03))], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m['stair'], c); tube('tread edge', [(x - .15, yS + .03, z - .025), (x - .15, yN - .03, z - .025)], (.008, .03), st, c, True)
    sl = dz / dx; f = lambda x, h=0.: z0 + (x - x0) * sl + h
    for y in (yN, yS):
        tube('stringer', [(-13.08, y, f(-13.08, -.10)), (-8.42, y, f(-8.42, -.10))], (.022, .085), st, c, True)
        for h, r in ((1.03, (.03, .026)), (.93, (.014, .014)), (.13, (.014, .016))): tube('stair rail', [(-13.04, y, f(-13.04, h)), (-8.44, y, f(-8.44, h))], r, st, c, True)
        k = 34
        for i in range(1, k): x = -13.04 + (4.6) * i / k; tube('baluster', [(x, y, f(x, .12)), (x, y, f(x, .94))], .0085, st, c, True)
        for x, zb, zt in ((-13.05, -1.43, .0), (-10.665, f(-10.665, -.1), 1.20), (-8.42, 1.25, 2.62)): tube('newel', [(x, y, zb), (x, y, zt)], (.036, .036), st, c, True)
        box('lamp', -13.10, -13.00, y - .05, y + .05, 0, .13, m['gutter'], c, turn=False); ball('bulb', (-10.665, y, 1.235), .035, m['gutter'], c); ball('bulb', (-8.42, y, 2.69), .045, m['gutter'], c); tube('bulb holder', [(-8.42, y, 2.58), (-8.42, y, 2.66)], .05, st, c, True)
    tube('leg', [(-10.68, 1.45, -1.43), (-10.68, 1.45, f(-10.68, -.15))], (.05, .05), st, c, True); tube('leg beam', [(-10.68, yS, f(-10.68, -.2)), (-10.68, yN, f(-10.68, -.2))], (.04, .05), st, c, True)
def ball(name, p, r, mat, c):
    V, F = [], []; n, k = 12, 8
    for j in range(1, k): a = math.pi * j / k; V += [(p[0] + r * math.sin(a) * math.cos(2 * math.pi * i / n), p[1] + r * math.sin(a) * math.sin(2 * math.pi * i / n), p[2] + r * 1.15 * math.cos(a)) for i in range(n)]
    V += [(p[0], p[1], p[2] + r * 1.15), (p[0], p[1], p[2] - r * 1.15)]; F = [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(k - 2) for i in range(n)] + [(len(V) - 2, i, (i + 1) % n) for i in range(n)] + [(len(V) - 1, (k - 2) * n + (i + 1) % n, (k - 2) * n + i) for i in range(n)]; return mesh(name, V, F, mat, c, smooth=True)
LEAN = {'grey sheet': '#5c616d', 'blue sheet': '#40607c'}
# ------------------------------------------------------------------ first and ground floor
def lean_to(name, f, low, top, pitch, phase, mat, c, rib=((0, 0), (.02, .032), (.06, .032), (.08, 0))):
    """low = (x at south end, y south, x at north end, y north) of the lower edge, top = the same at the wall"""
    ring = [(low[0], low[1]), (top[0], top[1]), (top[2], top[3]), (low[2], low[3])]; sheet(name, f, [ring], 1, phase, pitch, mat, c, rib=rib, flank=surf(mat.name + ' rib', rgb=LEAN[mat.name], rough=.5)); sheet(name + ' under', f, [ring], 1, phase, 3., MAT['dim'], c, rib=(), lift=-.02, flip=True)
    q = lambda x, y, d: (x, y, float(f(x, y)) + d); tube(name + ' beam', [q(low[0] + .12, low[1] + .05, -.06), q(low[2] + .12, low[3] - .05, -.06)], (.02, .025), MAT['steel'], c, True)
    for t in (.03, .5, .97): y = low[1] + (low[3] - low[1]) * t; xa, xb = low[0] + (low[2] - low[0]) * t, top[0] + (top[2] - top[0]) * t; yb = top[1] + (top[3] - top[1]) * t; tube(name + ' arm', [q(xa + .05, y, -.05), q(xb, yb, -.05)], (.016, .02), MAT['steel'], c, True)
def corner_caps(C, thick, z, c, mats_):
    """the outer walls overlap at the corners; a thin cap hides the double faces"""
    for k, (sx, sy) in dict(SW=(1, 1), SE=(-1, 1), NW=(1, -1), NE=(-1, -1)).items(): x, y = C[k]; q = .004; prism('corner cap', [(x - sx * q, y - sy * q), (x + sx * (thick + .03), y - sy * q), (x + sx * (thick + .03), y + sy * (thick + .03)), (x - sx * q, y + sy * (thick + .03))], z - .03, z + .004, mats_, c, turn=False)
def build_first(c='first'):
    m = MAT; outer_walls1(c); balcony(c); corner_caps(C1, .23, TOP1, c, m['white'])
    # what one sees behind the glass: dim rooms
    a, b = (-7.1, -3.6), (6.9, -3.75); prism('first floor slab', [(-7.40, -3.85), (7.12, -4.02), (7.47, 5.15), (-7.06, 5.27)], -1.40, FIRST, m['dimfloor'], c, turn=False)
    for x0, x1 in ((-2.43, -2.20), (2.13, 2.36)): prism('partition', [(x0, -3.7), (x1, -3.7), (x1 + .1, 5.0), (x0 + .1, 5.0)], FIRST, 1.67, m['dim'], c, turn=False)
    prism('partition', [(-7.0, -.05), (-2.4, -.2), (-2.4, -.05), (-7.0, .1)], FIRST, 1.67, m['dim'], c, turn=False); prism('partition', [(2.3, .9), (7.1, .8), (7.1, .95), (2.3, 1.05)], FIRST, 1.67, m['dim'], c, turn=False); prism('partition', [(-7.0, 1.95), (-2.4, 1.85), (-2.4, 2.0), (-7.0, 2.1)], FIRST, 1.67, m['dim'], c, turn=False)
    prism('first ceiling', [(-7.38, -3.84), (7.10, -4.0), (7.45, 5.13), (-7.04, 5.25)], 1.66, 1.70, m['dim'], c, turn=False); prism('first top', [(-7.19, -3.65), (6.90, -3.81), (7.25, 4.93), (-6.84, 5.06)], 1.70, 1.712, m['screed'], c, turn=False)
    court_lamps(c)
    lean_to('lean-to upper', lambda x, y: .3587 * x - .0104 * y + 4.465, (-8.55, -5.19, -8.345, .623), (-7.43, -5.19, -7.20, .623), .3455, .04 - .345 * 20 + .01, m['lean'], c)
    lean_to('lean-to blue', lambda x, y: .3283 * x - .0016 * y + 4.238, (-8.26, 2.74, -8.197, 5.306), (-7.13, 2.74, -7.03, 5.306), .2925, 2.825 - .2925 * 3, m['blue'], c, rib=((0, 0), (.014, .024), (.04, .024), (.054, 0)))
    # pipes on the west wall, switch and wall lamps
    for y, r in ((.50, .055), (.33, .05)): tube('downpipe', [(-7.33, y, 1.32), (-7.33, y, -.93), (-7.42, y + .12, -1.18), (-7.50, y + .28, -1.30)], r, m['pvc'], c, sides=12)
    for z in (1.15, -.85): tube('pipe clip', [(-7.28, .56, z), (-7.37, .58, z), (-7.39, .42, z), (-7.37, .26, z), (-7.26, .26, z)], .01, m['pvc'], c, sides=6)
    wall_lamp('wall lamp', (-7.44, -3.72, .24), (-1, 0), c, m['pvc'], .035, .12); wall_lamp('wall lamp', (-7.45, -3.84, .42), (-1, 0), c, m['plastic'], .05, .14)
LAMP_N = [(x, 5.262 - .0095 * x, .98) for x in (2.10, -2.20)]            # the two bracket lamps on the north wall, 06901
def court_lamps(c):
    """bronze bracket with a glass jar, beside the kitchen door and the glazed unit (06901); night light is in lit_court"""
    st = MAT['steel']; g = clear_glass('lamp jar', '#f3ead6', 1.5, .25)
    for x, y, z in LAMP_N:
        box('bracket plate', x - .05, x + .05, y, y + .02, z - .10, z + .10, st, c, turn=False); tube('bracket arm', [(x, y + .02, z + .03), (x, y + .07, z + .08), (x, y + .11, z + .06), (x, y + .11, z - .01)], .011, st, c)
        lathe('bracket cap', (x, y + .11, z - .06), [(.0, .06), (.045, .055), (.058, .0), (.05, .0)], st, c, 16); lathe('bracket jar', (x, y + .11, z - .22), [(.0, .0), (.035, .0), (.046, .03), (.046, .16)], g, c, 16)
def wall_lamp(name, p, out, c, mat, w=.05, h=.15):
    x, y, z = p; o = .07; a = (x, y - w) if out[0] else (x - w, y); b = (x + out[0] * o, y + w) if out[0] else (x + w, y + out[1] * o); box(name, min(a[0], b[0]), max(a[0], b[0]), min(a[1], b[1]), max(a[1], b[1]), z - h / 2, z + h / 2, mat, c, turn=False)
SG = lambda x, d=0.: (x, -4.27 - .0156 * x - d)          # front face of the ground floor
DECK = -4.60
def build_ground(c='ground'):
    m = MAT; lean_to('lean-to lower', lambda x, y: .3217 * x - .0182 * y + 1.115, (-8.603, -3.70, -8.40, .69), (-7.42, -3.84, -7.21, .69), .3455, .04 - .345 * 20 + .01, m['lean'], c)      # the lower awning
    m = MAT; outer_walls0(c); corner_caps({k: v if k != 'SW' else (-7.43, -4.155) for k, v in C0.items() if k in ('SW', 'SE')} | {k: C0[k] for k in ('NW', 'NE')}, .25, TOP0, c, m['clad'])
    prism('ground floor slab', [(-7.40, -4.12), (7.2, -4.36), (7.40, .72), (-7.22, .6)], DECK - .15, GROUND, m['dimfloor'], c, turn=False)
    for x0, x1 in ((-2.60, -2.37), (2.12, 2.35)): prism('partition', [(x0, -4.0), (x1, -4.0), (x1, .6), (x0, .6)], GROUND, -1.45, m['dim'], c, turn=False)
    prism('back wall', [(-7.2, .45), (7.35, .45), (7.35, .68), (-7.2, .68)], DECK - .15, -1.45, m['dim'], c, turn=False); prism('ground ceiling', [(-7.38, -4.1), (7.2, -4.34), (7.38, .7), (-7.2, .66)], -1.46, -1.41, m['dim'], c, turn=False); prism('ground top', [(-7.17, -3.9), (6.99, -4.12), (7.18, .69), (-6.96, .69)], -1.41, -1.385, m['screed'], c, turn=False)
    # white ledge and the rubble base
    for x0, x1 in ((-7.50, -2.42), (2.06, 6.86)): obox('ledge', SG(x0, .07), SG(x1, .07), 0, .2, -4.645, -4.51, m['white'], c)
    obox('ledge W', (-7.52, -2.50), (-7.515, -4.24), 0, .25, -4.26, -4.02, m['white'], c)
    obox('base S', SG(-7.43, .02), SG(-2.85, .02), 0, .3, -5.55, -4.645, m['rubble'], c); obox('base S', SG(1.45, .02), SG(6.86, .02), 0, .3, -6.3, -4.645, m['rubble'], c); obox('base SE', SG(6.86, .05), SG(7.32, .05), 0, .3, -6.3, -2.05, m['rubble'], c)
    obox('base W', (-7.20, .62), (-7.47, -4.16), 0, .3, -5.3, -4.05, m['rubble'], c)
    # deck, its stone front, the steps down to the east
    yd = lambda x: -6.70 - .0156 * x; prism('deck', [(-2.86, -4.28), (-2.86, yd(-2.86)), (1.50, yd(1.5)), (1.50, -4.28)], DECK - .04, DECK, m['deck'], c, turn=False); prism('deck base', [(-2.84, -4.3), (-2.84, yd(-2.84) + .02), (1.49, yd(1.5) + .02), (1.49, -4.3)], -5.9, DECK - .04, m['rubble'], c, turn=False)
    prism('deck kerb', [(-2.98, -4.25), (-2.98, yd(-3.)), (-2.86, yd(-2.9)), (-2.86, -4.25)], -5.6, DECK + .01, m['concrete'], c, turn=False)
    obox('threshold', SG(-2.30, .16), SG(1.97, .16), 0, .62, DECK, -4.52, m['concrete'], c)
    for i in range(8):
        x0, x1, z = 1.50 + .322 * i, 1.50 + .322 * (i + 1) + (1.6 if i == 7 else 0), DECK - .165 * (i + 1); prism('step', [(x0, -4.3), (x0, -6.62), (x1, -6.62), (x1, -4.3)], z - .03, z, m['tread'], c, turn=False); prism('step base', [(x0 - .002, -4.32), (x0 - .002, -6.60), (x1, -6.60), (x1, -4.32)], -6.15, z - .03, m['rubble'], c, turn=False); obox('riser', (x0, -6.62), (x0, -4.3), -.012, .0, z - .03, z + .165, m['concrete'], c)
        if i % 2 == 0 and i < 7: box('step light', x0 + .30, x0 + .44, SG(2)[1] - .045, SG(2)[1], z + .07, z + .17, m['gutter'], c, turn=False)
    deck_rail(c)
    for x in (-2.50, 2.28, -7.18, 6.80): lamp_updown((x, SG(x)[1] - .02, -2.98), c)
RAILX = (-2.635, -1.31, .07, 1.468)
def deck_rail(c):
    """black railing of the deck with its diamond wire mesh"""
    st = MAT['steel']; y = -6.525; zt = -3.79
    for x in RAILX: tube('deck post', [(x, y, -5.9), (x, y, zt)], (.03, .03), st, c, True)
    run = [(RAILX[0], y), (RAILX[3], y)]; E = [(2.78, y, -4.62), (4.10, y, -5.05)]
    for h, r in ((zt, (.032, .03)), (-4.035, (.012, .012)), (-4.665, (.012, .012))): tube('deck rail', [(*run[0], h), (*run[1], h)], r, st, c, True)
    for h, r in ((0, (.03, .03)), (-.25, (.012, .012)), (-.88, (.012, .012))): tube('step rail', [(RAILX[3], y, zt + h), (2.78, y, -4.44 + h), (4.08, y, -5.10 + h)], r, st, c, True)
    for x, z in ((2.78, -4.44), (4.08, -5.10)): tube('deck post', [(x, y, z - 1.25), (x, y, z)], (.03, .03), st, c, True)
    V, F = [], []; z0, z1 = -4.665, -4.035; h = z1 - z0; p = .085; x = RAILX[0] - h
    def wire(a, b): tube_list.append((a, b))
    tube_list = []
    while x < RAILX[3]:
        for s in (1, -1):
            xa, xb = (x, x + h) if s > 0 else (x + h, x); lo, hi = RAILX[0], RAILX[3]; ta, tb = 0., 1.; d = xb - xa
            for lim, sgn in ((lo, 1), (hi, -1)):
                fa, fb = (xa - lim) * sgn, (xb - lim) * sgn
                if fa < 0 and fb < 0: ta = tb = 0; break
                if fa < 0: ta = max(ta, fa / (fa - fb))
                elif fb < 0: tb = min(tb, fa / (fa - fb))
            if tb - ta > .02: wire((xa + d * ta, y, z0 + h * ta), (xa + d * tb, y, z0 + h * tb))
        x += p
    for a, b in tube_list: k = len(V); a, b = Vector(a), Vector(b); w = Vector((.0032, 0, 0)); V += [a - w, a + w, b + w, b - w]; F.append((k, k + 1, k + 2, k + 3))
    mesh('deck mesh', V, F, st, c)
def lamp_updown(p, c): x, y, z = p; tube('outdoor lamp', [(x, y - .05, z - .08), (x, y - .05, z + .08)], .035, MAT['plastic'], c, sides=12)
# ------------------------------------------------------------------ glass canopy
def build_canopy(c='canopy'):
    st = MAT['steel']; z = lambda y: -1.765 + (y + 4.35) * .088; X = (-2.60, -1.283, .09, 1.44); yf = lambda x: -6.495 - .0156 * x
    g = [(-3.007, -6.60, z(-6.60)), (1.845, -6.685, z(-6.685)), (1.845, -4.33, z(-4.33)), (-3.007, -4.25, z(-4.25))]; glass = clear_glass('canopy glass', '#c9d3d3', 1.8, .07); mesh('canopy glass', [(p[0], p[1], p[2] + .035) for p in g], [(0, 1, 2, 3)], glass, c)
    for x in X: tube('canopy rafter', [(x, -4.25, z(-4.25)), (x, yf(x) - .05, z(yf(x)))], (.022, .03), st, c, True)
    for y in (-6.47, -5.97, -5.46): tube('canopy bar', [(X[0], y - .0156 * X[0], z(y)), (X[3], y - .0156 * X[3], z(y))], (.018, .022), st, c, True)
    for x in (-1.792, -.583, .634): mesh('canopy joint', [(x - .012, -6.62, z(-6.62) + .04), (x + .012, -6.62, z(-6.62) + .04), (x + .012, -4.3, z(-4.3) + .04), (x - .012, -4.3, z(-4.3) + .04)], [(0, 1, 2, 3)], MAT['cap'], c)
    e = [(p[0], p[1], p[2] + .035) for p in g]; tube('canopy edge', e + e[:1], (.006, .006), MAT['cap'], c, True)
    for x in RAILX: tube('canopy post', [(x, -6.525, -3.79), (x, -6.525, z(-6.5))], (.03, .03), st, c, True)
# ------------------------------------------------------------------ site
def build_site(c='site'):
    m = MAT; zc = COURT; bl = lambda x: 8.80 + .0929 * x
    # paving: courtyard under the wing and the west garden
    prism('courtyard', [(-7.06, 5.28), (6.50, 5.16), (6.50, 9.345), (.66, 8.66), (.50, 8.24), (.36, 8.095), (-2.4, 7.41), (-4.62, 7.74), (-5.85, 7.89), (-9.65, 7.89), (-9.72, 6.96), (-8.9, 6.9), (-8.55, 4.33), (-7.10, 4.30)], zc - .12, zc, m['slate'], c, turn=False); prism('garden path', [(-11.97, 4.33), (-8.55, 4.33), (-8.9, 6.9), (-9.72, 6.96), (-11.6, 6.4)], zc - .12, zc - .002, m['slate'], c, turn=False)
    prism('lawn', [(-11.89, 1.15), (-7.27, 1.15), (-7.12, 4.32), (-12.00, 4.33)], zc - .15, zc + .01, m['lawn'], c, turn=False)
    # the pool's stone edge and its water, where the outside stairs hide them in 0099
    prism('pool edge', [(-12.55, .80), (-11.87, .80), (-12.04, 5.30), (-12.72, 5.30)], zc - .2, zc, surf('pool edge', rgb='#a7a9b4', rough=.55), c, turn=False); prism('pool water', [(-16.5, .80), (-12.55, .80), (-12.72, 5.30), (-16.5, 5.30)], zc - .3, zc - .06, surf('pool water', rgb='#86d5ea', rough=.12), c, turn=False)
    # blue wall: as measured on 0099 west of x = -3.27. Behind the house its top is stepped: three level stretches, dropping at x .38 and 3.20 (0190 0191 06899 06901 06903).
    # Top faces bare cement, front lip and the short end faces painted blue like the wall (0190 0191)
    runs = [[(-9.4, 8.25, 1.265), (-8.3, 8.25, 1.21), (-7.1, 8.25, 1.15), (-6.0, 8.25, 1.09), (-4.6, 8.25, .95), (-3.27, 8.25, .85), (.38, 8.615, .85)], [(.38, 8.615, .55), (3.20, 8.942, .55)], [(3.20, 8.942, .22), (7.80, 9.483, .22)]]
    for k, run in enumerate(runs):
        zb = zc - .1 if k < 2 else LANDING_E - .05; n = len(run); quad = lambda A, B: [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]
        mesh('blue wall', [(x, y, zb) for x, y, t in run] + [(x, y, t) for x, y, t in run], quad(0, 0), m['bluewall'], c); mesh('blue wall top', [(x, y, t) for x, y, t in run] + [(x, y + .20, t) for x, y, t in run], quad(0, 0), m['concrete'], c)
        mesh('blue wall back', [(x, y + .20, t) for x, y, t in run] + [(x, y + .20, zb) for x, y, t in run], quad(0, 0), m['concrete'], c); x, y, t = run[-1]; lo = runs[k + 1][0][2] if k < 2 else zb; mesh('blue wall step', [(x, y, lo), (x, y + .20, lo), (x, y + .20, t), (x, y, t)], [(0, 1, 2, 3)], m['bluewall'], c)
        (xa, ya, ta), (xb, yb, tb) = run[-2:]; u = .07 / math.hypot(xb - xa, yb - ya); obox('blue wall lip', (xa, ya), (xb, yb), -.012, .004, tb - .07, tb - .001, m['bluewall'], c)
        if k < 2: obox('blue wall lip', (xb - (xb - xa) * u, yb - (yb - ya) * u), (xb, yb), -.012, .004, lo - .07, tb - .001, m['bluewall'], c)
    x, y, t = runs[0][0]; mesh('blue wall end', [(x, y + d, z) for d in (0, .2) for z in (zc - .1, t)], [(0, 1, 3, 2)], m['concrete'], c)
    # planter: brick-tiled kerb with a cement top; its east end turns in to the wall with a clipped corner beside the barbecue (measured on 06899)
    k = [(-10.1, 7.87, -.68), (-5.85, 7.87, -1.02), (-4.62, 7.72, -1.02), (-2.40, 7.39, -.985), (.377, 8.076, -.967), (.519, 8.226, -.967), (.622, 8.645, -.967)]; P = np.array(k); N = [np.array([-(b - a)[1], (b - a)[0]]) / np.hypot(*(b - a)[:2]) for a, b in zip(P[:-1], P[1:])]; I = []
    for i in range(len(P)): a, b = N[max(0, i - 1)], N[min(len(N) - 1, i)]; q = (a + b) / np.linalg.norm(a + b); I.append(tuple(P[i][:2] + q * .17 / float(q @ a)))
    for i in range(len(P) - 1):
        (xa, ya, ta), (xb, yb, tb) = k[i], k[i + 1]; ia, ib = I[i], I[i + 1]; mesh('planter', [(xa, ya, zc), (xb, yb, zc), (xb, yb, tb), (xa, ya, ta)], [(0, 1, 2, 3)], m['kerb'] if i == 0 else m['kerbdark'], c); mesh('planter', [(*ib, zc), (*ia, zc), (*ia, ta), (*ib, tb)], [(0, 1, 2, 3)], m['plaster'], c); mesh('planter top', [(xa, ya, ta + .004), (xb, yb, tb + .004), (*ib, tb + .004), (*ia, ta + .004)], [(0, 1, 2, 3)], m['concrete'], c)
    V = [(-10.0, 8.0, -.78), (*I[1], -1.10), (*I[3], -1.10), (-2.4, 8.34, -1.05), (-5.85, 8.26, -1.02), (-9.4, 8.26, -.70), (*I[4], -1.10), (*I[6], -1.10)]; mesh('planter soil', V, [(0, 1, 4, 5), (1, 2, 3, 4), (2, 6, 7, 3)], m['earth'], c)
    # retaining wall with the pump platform
    prism('retaining wall', [(-11.90, .70), (-7.16, .70), (-7.16, 1.16), (-11.92, 1.16)], -3.6, -1.20, m['oldwall'], c, turn=False); prism('retaining wall top', [(-11.90, .67), (-7.30, .67), (-7.27, 1.19), (-11.92, 1.19)], -1.20, -1.17, m['concrete'], c, turn=False)
    prism('stone slab', [(-11.43, .78), (-10.85, .71), (-10.79, 1.30), (-11.37, 1.33)], -1.17, -1.10, m['plaster'], c, turn=False); prism('pump platform', [(-8.35, 1.1), (-7.27, 1.1), (-7.22, 2.25), (-8.20, 2.25)], zc, -1.15, m['plaster'], c, turn=False)
    tank = surf('tank', rgb='#e4dfd0', rough=.5); lathe('pressure tank', (-7.565, .855, -.93), [(.0, 0), (.09, .01), (.137, .06), (.137, .33), (.118, .385), (.05, .41), (.0, .415)], tank, c)
    for dy in (-.11, .10): tube('navy bundle', [(-7.98, 1.60 + dy, -1.05), (-7.36, 1.63 + dy, -1.05)], .10 if dy < 0 else .09, m['navy'], c, sides=14)
    tube('pump', [(-7.45, .88, -1.07), (-7.75, .98, -1.07)], .075, m['plastic'], c, sides=14); tube('pump pipe', [(-7.62, 1.0, -.9), (-7.62, .98, -1.17)], .03, m['gutter'], c)
    for i, (x, y) in enumerate(((-8.95, .93), (-8.72, .93), (-8.49, .94), (-8.26, .95))): pot((x, y, -1.17), .105 if i == 0 else .085, m['plastic'] if i == 0 else m['gutter'], c)
    for (x, y, t) in ((-7.62, 4.95, -100), (-7.72, 4.25, -84)): chair('garden chair', x, y, zc, t, c)
    courtyard(c)
    # the slope the back rooms stand on; east side: landing and steps (not seen from 0099)
    prism('solid ground', [(-7.20, .70), (7.40, .70), (7.48, 5.12), (-7.06, 5.26)], -4.75, -1.45, m['screed'], c, turn=False)
    # four broad steps down to the east landing, and the stairs along the east side (0161 0187 0190 0191, levels from the survey)
    for i in range(4): x = 6.50 + .335 * i; z = COURT - .175 * i; box('east step riser', x, x + .335 if i < 3 else 7.84, 5.16 if i < 3 else 5.16, 9.38 + .03 * i, z - .9, z - .025, m['plaster'], c, turn=False) if i else None; prism('east step tread', [(x, 5.16), (x + .33, 5.16), (x + .33, 9.40 + .03 * i), (x, 9.38 + .03 * i)], z - .025, z, m['slate'], c, turn=False) if i else None
    prism('east landing', [(7.50, 5.14), (10.14, 5.14), (10.19, 9.80), (7.50, 9.54)], -3.3, LANDING_E - .025, m['plaster'], c, turn=False); prism('east landing top', [(7.50, 5.14), (10.10, 5.14), (10.15, 9.80), (7.50, 9.54)], LANDING_E - .025, LANDING_E, m['slate'], c, turn=False)
    y, z = 5.14, LANDING_E
    for n, flat_ in ((12, .95), (6, .5)):
        for i in range(n): z -= .1665; prism('east stair', [(7.95, y - .312), (9.72, y - .312), (9.72, y), (7.95, y)], z - .6, z - .025, m['plaster'], c, turn=False); prism('east stair tread', [(7.95, y - .312), (9.72, y - .312), (9.72, y), (7.95, y)], z - .025, z, m['slate'], c, turn=False); y -= .312
        prism('east stair landing', [(7.95, y - flat_), (9.72, y - flat_), (9.72, y), (7.95, y)], z - .6, z, m['slate'], c, turn=False); y -= flat_
    X = [7.62, 8.9, 10.25]; V = [(x, 9.50 + .1 * (x - 7.4), z_) for x in X for z_ in (-2.3, -.03)]; mesh('east stone wall', V, [(0, 2, 3, 1), (2, 4, 5, 3)], m['fieldstone'], c); mesh('east stone wall top', [(x, 9.49 + .1 * (x - 7.4) + d, -.03) for x in X for d in (0, .25)], [(0, 2, 3, 1), (2, 4, 5, 3)], m['concrete'], c)
    a, b = Vector((10.05, 5.19, LANDING_E)), Vector((10.10, 9.72, LANDING_E))
    for t in (0, .33, .66, 1): q = a.lerp(b, t); tube('landing rail post', [q - Vector((0, 0, .8)), q + Vector((0, 0, 1.0))], .025, m['steel'], c, True)
    for h, r in ((1.0, .025), (.84, .012), (.14, .012)): tube('landing rail', [a + Vector((0, 0, h)), b + Vector((0, 0, h))], r, m['steel'], c, True); tube('landing rail', [(9.80, 5.16, LANDING_E + h), (9.80, 1.25, LANDING_E + h - 2.05)], r, m['steel'], c, True)
def courtyard(c):
    """what stands in the courtyard (positions measured on 0190 and 0191, looks from 06899-06906)"""
    m = MAT; z = COURT; w = m['slatwood']; st = m['steel']
    x0, x1, y0, y1, h = 2.40, 4.56, 7.20, 7.86, z + .74; n = 8
    for i in range(n): y = y0 + (y1 - y0) * (i + .5) / n; tube('court table', [(x0, y, h - .012), (x1, y, h - .012)], (.034, .011), w, c, True)
    for x in (x0 + .12, (x0 + x1) / 2, x1 - .12): tube('court table bar', [(x, y0 + .02, h - .035), (x, y1 - .02, h - .035)], (.02, .012), st, c, True)
    for x in (x0 + .30, x1 - .30):
        for a, b in ((y0 + .03, y1 + .02), (y1 - .03, y0 - .02)): tube('court table leg', [(x, a, h - .04), (x, b, z)], .012, st, c)
    tube('court table rod', [(x0 + .30, (y0 + y1) / 2, z + .37), (x1 - .30, (y0 + y1) / 2, z + .37)], .009, st, c)
    for x, t in ((2.74, -3), (3.40, 2), (4.10, -2)): folding_chair((x, 7.02, z), 180 + t, c)
    for x, t in ((2.70, 2), (3.36, -2), (4.14, 4)): folding_chair((x, 8.10, z), t, c)
    kettle_bbq((1.665, 8.06, z), c)
    for d, zt in ((.36, COURT + .165), (.0, COURT + .33)): a, b = (4.35, 5.215), (-2.30, 5.270); q = .74 if d else .32; prism('court step', [(b[0], b[1]), (a[0], a[1]), (a[0] + .02, a[1] + q), (b[0] + .02, b[1] + q)], z, zt, m['slate'], c, turn=False)
def folding_chair(p, turn, c):
    """folding garden chair: black bars in an X, five timber slats for the seat, two for the back; faces -y when turn = 0"""
    t = math.radians(turn); R = lambda a, b, h: (p[0] + a * math.cos(t) - b * math.sin(t), p[1] + a * math.sin(t) + b * math.cos(t), p[2] + h); w, st = MAT['slatwood'], MAT['steel']
    for s in (-1, 1):
        tube('folding chair', [R(s * .19, -.24, 0), R(s * .19, .16, .46), R(s * .19, .25, .82)], (.008, .013), st, c, True); tube('folding chair', [R(s * .17, .24, 0), R(s * .17, -.19, .44)], (.008, .013), st, c, True)
    for b in (-.24, .24): tube('folding chair', [R(-.19, b, .012), R(.19, b, .012)], .008, st, c)
    for i in range(6): b = -.19 + .072 * i; tube('folding chair seat', [R(-.20, b, .455), R(.20, b, .455)], (.029, .008), w, c, True)
    for h, b in ((.66, .222), (.79, .253)): tube('folding chair back', [R(-.20, b - .012, h), R(.20, b - .012, h)], (.007, .034), w, c, True)
def kettle_bbq(p, c):
    x, y, z = p; n = 28; prof = [(.02, .58), (.13, .60), (.21, .66), (.25, .75), (.262, .80), (.262, .815), (.25, .87), (.20, .945), (.11, .99), (.02, 1.0)]; V = [(x + r * math.cos(i * 2 * math.pi / n), y + r * math.sin(i * 2 * math.pi / n), z + h) for r, h in prof for i in range(n)]; m = surf('enamel', rgb='#060607', rough=.12)
    mesh('kettle', V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)], m, c, smooth=True); ring = [(x + .266 * math.cos(i * 2 * math.pi / n), y + .266 * math.sin(i * 2 * math.pi / n), z + .805) for i in range(n + 1)]; tube('kettle rim', ring, .006, MAT['cap'], c, sides=6)
    for a in (40, 160, 280): u, v = math.cos(math.radians(a)), math.sin(math.radians(a)); tube('kettle leg', [(x + .12 * u, y + .12 * v, z + .64), (x + .27 * u, y + .27 * v, z + .02)], .012, MAT['cap'], c)
    tube('kettle handle', [(x - .07, y, z + .99), (x - .07, y, z + 1.05), (x + .07, y, z + 1.05), (x + .07, y, z + .99)], .012, MAT['plastic'], c, sides=8); tube('kettle ash', [(x, y, z + .34), (x, y, z + .37)], .17, MAT['cap'], c, sides=20)
def lathe(name, p, prof, mat, c, n=24):
    """turned body: prof = [(radius, height)] above the point p"""
    V = [(p[0] + r * math.cos(i * 2 * math.pi / n), p[1] + r * math.sin(i * 2 * math.pi / n), p[2] + h) for r, h in prof for i in range(n)]; return mesh(name, V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)], mat, c, smooth=True)
def pot(p, r, mat, c):
    """low bowl with soil"""
    h = r * 1.15; lathe('pot', p, [(.0, 0), (r * .62, 0), (r, h), (r * .88, h), (r * .84, h - .018)], mat, c, 16); mesh('pot soil', [(p[0] + r * .86 * math.cos(i * math.pi / 8), p[1] + r * .86 * math.sin(i * math.pi / 8), p[2] + h - .02) for i in range(16)], [tuple(range(16))], MAT['earth'], c)
# ------------------------------------------------------------------ night lights (only lamps and their glowing parts)
WARM, AMBER, COOL = (1, .56, .32), (1, .50, .20), (1, .50, .29)
def bulb_light(c, p, power, color=WARM, size=.05, spot=None, to=(0, 0, -1)):
    l = bpy.data.lights.new('lamp', 'SPOT' if spot else 'POINT'); l.energy = power; l.color = color; l.shadow_soft_size = 0      # a point without size lights the same but is not itself seen as a white disc
    if spot: l.spot_size = math.radians(spot); l.spot_blend = .6
    o = bpy.data.objects.new('lamp', l); col(c).objects.link(o); o.location = p
    if spot: o.rotation_euler = Vector(to).to_track_quat('-Z', 'Y').to_euler()
    return o
def glowing(name, color, power): return paint('glow ' + name, '#ffffff', .5, glow=color, glow_power=power)
def shine_only(o):
    """seen by the camera and in mirrors, but the light itself comes from the lamp beside it (keeps the picture free of grain)"""
    o.visible_diffuse = False; o.visible_shadow = False; return o
LED_W = 14.
def led(c, a, b, n, power=LED_W, color=COOL, r=.016, lamps=True):
    """light line from a to b on the under side of a bar; n = direction it shines in; power in watts per metre"""
    a, b, n = Vector(a), Vector(b), Vector(n).normalized(); L = (b - a).length; shine_only(tube('light line', [a, b], r, glowing('line', (1, .90, .76), 9), c, True))
    if not lamps: return
    l = bpy.data.lights.new('line', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = L, .03; l.energy = power * L; l.color = color; o = bpy.data.objects.new('line', l); col(c).objects.link(o); o.visible_camera = False
    o.location = (a + b) / 2 + n * .03; x = (b - a).normalized(); z = -n; y = z.cross(x).normalized(); z = x.cross(y); o.matrix_world = Matrix.Translation(o.location) @ Matrix((x, y, z)).transposed().to_4x4()
def build_lit_loft(c='lit_loft'):
    """light lines under the ridge at every frame, along the valleys, the wing's and the dormers' ridges (06457-06460), lamps with bamboo shades"""
    R = roof_plan(); d = .315; P = lambda f, x, y, k=d: (x, y, float(f(x, y)) - k); down = (0, 0, -1)
    for x in FRAMES:
        ys = max(-1.20, valley(G.zAW if x < R['ra'] else G.zAE, x) if CHEEK[0] < x < CHEEK[1] else valley(G.zBW if x < R['rb'] else G.zBE, x) if CHEEK[2] < x < CHEEK[3] else -9); yn = min(1.14, float(np.interp(x, [-2.977, R['rw'], 6.60], [6.30, R['yW'], 6.40])))
        if ys < -.35: led(c, P(G.zS, x, -.04), P(G.zS, x, ys), (0, .7, -.7), LED_W)
        led(c, P(G.zN, x, .04), P(G.zN, x, yn), (0, -.7, -.7), LED_W)
    for f, e in ((G.zWW, (-1.80, 5.30)), (G.zWE, (5.42, 5.32))): led(c, P(f, R['rw'], R['yW']), P(f, *e, .26), (0, -.3, -1), LED_W)
    led(c, (R['rw'], R['yW'], 5.72), (R['rw'], 9.45, 5.72), down, LED_W)
    for y in (2.77, 3.87, 4.97, 6.07, 7.17, 8.27, 9.37):
        for f, s_ in ((G.zWW, -1), (G.zWE, 1)): led(c, P(f, R['rw'] + .06 * s_, y), P(f, R['rw'] + .45 * s_, y), down, lamps=False)
    for f, g, xr, yv, h in ((G.zAW, G.zAE, R['ra'], R['yA'], R['hA']), (G.zBW, G.zBE, R['rb'], R['yB'], R['hB'])):
        led(c, (xr, yv, 6.68), (xr, SILL_Y + .35, 6.68), down, LED_W)
        for q, e in ((f, h[1]), (g, h[4])): led(c, P(q, xr, yv), P(q, e[0], e[1]), (0, .5, -1), LED_W)
    for x in LAMPS: shine_only(ball('shade glow', (x, .05, 5.24), .085, glowing('shade', (1, .72, .30), 7), c)); bulb_light(c, (x, .05, 5.02), 9, WARM, .10)
    for y in (-2.7, -1.5, -.3, .9, 2.1): shine_only(ball('balcony bulb', (8.1, y, 1.25), .045, glowing('bulb', (1, .70, .32), 14), c)); bulb_light(c, (8.1, y, 1.18), 3.5, AMBER, .05); tube('balcony cord', [(8.1, y, 1.3), (8.1, y, 1.8)], .008, MAT['plastic'], c)
def build_lit_court(c='lit_court'):
    """bulbs on ropes under the loft deck (one measured on 0190/0191, the grid read off 06899-06906) and the two wall lamps of the house"""
    rope = surf('rope', rgb='#8a6f4c', rough=.9); G_ = [(4.57, 6.06, 1.05), (2.55, 6.10, 1.0), (.50, 6.15, 1.02), (-1.55, 6.2, 1.0), (4.9, 7.2, 1.25), (2.9, 7.2, .95), (.9, 7.15, .95), (-1.1, 7.1, 1.0), (4.9, 8.5, 1.15), (2.9, 8.35, 1.0), (.9, 8.1, .98)]
    for x, y, z in G_: shine_only(ball('court bulb', (x, y, z), .048, glowing('bulb', (1, .70, .32), 14), c)); tube('court rope', [(x, y, z + .05), (x, y, 1.72)], .011, rope, c); tube('court socket', [(x, y, z + .045), (x, y, z + .10)], .022, MAT['plastic'], c); bulb_light(c, (x, y, z - .06), 12, AMBER, .05)
    for x, y, z in LAMP_N: bulb_light(c, (x, y + .16, z - .16), 16, AMBER, .05)
def build_lit_out(c='lit_out'):
    """stairs, wall lamps, step lights, floor spots and the light line on the stone base"""
    for y in (.945, 1.965):
        shine_only(ball('stair lamp', (-13.05, y, .065), .06, glowing('globe', (1, .78, .50), 14), c)); bulb_light(c, (-13.05, y, .22), 22, WARM, .06)
    shine_only(ball('stair lamp', (-8.42, .945, 2.69), .05, glowing('globe', (1, .78, .50), 14), c)); bulb_light(c, (-8.50, .88, 2.72), 48, WARM, .05)
    for x in (-2.50, 2.28, 6.80):      # lamps that shine up and down the stone piers
        y = SG(x)[1] - .09
        for dz in (-1, 1): bulb_light(c, (x, y, -2.98 + .10 * dz), 48, WARM, .03, 75, (0, .22, dz)); shine_only(tube('pier lamp glow', [(x, y, -2.98 + .083 * dz), (x, y, -2.98 + .088 * dz)], .03, glowing('globe', (1, .78, .50), 14), c, sides=12))
    for i in (0, 2, 4, 6): x = 1.50 + .322 * i + .37; z = DECK - .165 * (i + 1) + .12; y = SG(x)[1] - .05; shine_only(obox('step glow', (x - .06, y), (x + .06, y), -.002, 0, z - .04, z + .04, glowing('step', (.85, .92, 1), 8), c)); bulb_light(c, (x, y - .05, z), 1.2, (.85, .92, 1), .04)
    for x in (3.35, 5.35): bulb_light(c, (x, SG(x)[1] - .28, -5.75), 22, (1, .80, .50), .03, 60, (0, .30, 1))          # spots at the foot of the stone wall
    bulb_light(c, (7.57, 1.95 + 1.0, .95), 24, WARM, .06); shine_only(ball('east wall lamp', (7.50, 2.95 + .95, .95), .05, glowing('globe', (1, .78, .50), 14), c))
    for a, b in (((7.55, 4.9, -2.05), (7.40, .8, -2.05)), ((7.40, .8, -2.05), (7.40, .8, -4.2)), ((7.40, .8, -4.2), (7.33, -3.9, -4.2)), ((7.33, -3.9, -4.2), (7.33, -4.45, -2.05))): led(c, a, b, (1, 0, 0), 5, WARM)
# ------------------------------------------------------------------
MAT = {}
def build(parts=None):
    parts = LAYERS if parts is None else parts; MAT.clear(); MAT.update(mats())
    for p in parts: globals()['build_' + p](p) if 'build_' + p in globals() else print('not made yet:', p)
