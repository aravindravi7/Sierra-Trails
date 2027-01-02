"""Shared building parts for shell.py and rooms.py. Import AFTER kit3d:  from kit3d import *; from parts import *
CORRECTION TO plan.py (measured with point() on 6-8 photos each, +-2 cm). The walls are not a true rectangle: the long sides run 0.6 degrees, the short sides 2.2 degrees off
the roof. kit3d.wf() is up to 17 cm off at the outer corners. So this file brings its own wf(x, y) (same plan numbers in, true place out) and puts it into kit3d as
well, so box() and prism() follow. Nothing else to do: keep using plan.py's numbers with the wf() you get from here.
  True corners of the first floor in house metres: SW (-7.42,-3.87)  SE (7.14,-4.04)  NW (-7.07,5.29)  NE (7.49,5.16).  Balcony floor z -1.185 (a step below the room floor), slab bottom -1.375.
  The walls between bed2 | living | bed1 are .24 thick, centre lines at plan x -2.31 and 2.25 (not -2.45 and 2.23).
ALL functions below take HOUSE-FRAME points a, b = the left and right end of the OUTER face as seen from outside; 'inset' is measured inwards from that face.
  M(name)                                     shared paint: white inside wine steel glass rail deck curtain sheer tile cut timber slab stone dark
  obox(name, a, b, t0, t1, z0, z1, mat, c)    box along a->b from inset t0 to inset t1
  wall(name, a, b, thick, z0, z1, holes, mat, c, cut=None, inner=None)   wall with holes [(s0, s1, bottom, top)] (s = metres from a); cut = height where it is sliced (top gets M('cut'))
  window(name, a, b, z0, z1, bars, levels, c, ...)   dark red timber frame + glass between a and b (house points of the hole's ends); bars = s positions of the uprights (or (s, width)), levels = heights of level bars
  curtain(name, a, b, z0, z1, c, inset=.25, mat=None, pleat=.11, deep=.05, tie=None)   hanging pleated curtain; tie = 'left'|'right'|'mid' gathers it at 1 m
  black_rail(name, pts, height, c, bars='level'|'upright', n=7, post=.05)   black steel railing along 3D floor points
  balcony(c)                                  the whole first-floor balcony: slab, wood tile, posts, wires, timber rail, two pairs of chairs and the stool
  chair_pair(name, x, y, z, turn, c)          two timber chairs with the small table between them (turn in degrees; 0 = facing south)
  outer_walls1(c, cut=None, sides='SWNE') / outer_walls0(c, cut=None, sides='SWE')   first / ground floor outer walls with their real openings, frames, glass and curtains (both layers can share them)
"""
import math, random, numpy as np, kit3d as K
from kit3d import *
# ---------------------------------------------------------------- true place of plan numbers
_E = dict(SW=(-.163, -.147), SE=(-.116, .152), NW=(-.106, -.134), NE=(-.055, .195))
def wf(x, y):
    """plan (wall-frame) numbers -> true house metres"""
    X, Y = x + .0314 * y, y - .0314 * x; u = min(1, max(0, (x + 7.13) / 14.51)); v = min(1, max(0, (y + 3.95) / 9.15))
    ey = (1 - v) * ((1 - u) * _E['SW'][1] + u * _E['SE'][1]) + v * ((1 - u) * _E['NW'][1] + u * _E['NE'][1])
    xs = (-7.13, -6.78, -6.0, -5.2, -3.4, -2.82, -2.45, -2.08, -1.5, 6.6, 6.82, 7.38); es = (-.163, -.08, -.08, 0, 0, .0, .12, .0, 0, 0, .0, -.116); ex = float(np.interp(x, xs, es)) * (1 - .35 * v)
    return (X + ex, Y + ey)
K.wf = wf
# ---------------------------------------------------------------- paints
_P = dict(white=('#eef0f2', .75), inside=('#e9e7e2', .8), wine=('#26100d', .38), steel=('#09090b', .4), rail=('#b9743a', .5), curtain=('#9da09d', .9), sheer=('#c6c9c6', .9), tile=('#70402c', .45), cut=('#a8442c', .7), timber=('#a9673a', .55), slab=('#eceef0', .7), stone=('#8b8f93', .85), dark=('#101114', .8), oak=('#b9722f', .5))
def clear_glass(name='clear glass', tint='#dbe0de', shine=1.5, haze=0):
    """thin window glass, right from both sides (kit3d's glass mirrors the sky when a pane is seen from its back)"""
    m, n, b, old = K._mat(name)
    if old: return m
    L = m.node_tree.links; t = n.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value = lin(tint); g = n.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = .02; w = n.new('ShaderNodeLayerWeight'); w.inputs[0].default_value = .5; p = n.new('ShaderNodeMath'); p.operation = 'POWER'; p.inputs[1].default_value = 5; L.new(w.outputs['Facing'], p.inputs[0])
    a = n.new('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; a.inputs[1].default_value = .96 * shine; a.inputs[2].default_value = .04 * shine; L.new(p.outputs[0], a.inputs[0]); c = n.new('ShaderNodeClamp'); L.new(a.outputs[0], c.inputs[0]); x = n.new('ShaderNodeMixShader'); L.new(c.outputs[0], x.inputs[0]); L.new(t.outputs[0], x.inputs[1]); L.new(g.outputs[0], x.inputs[2]); out = x.outputs[0]
    if haze: d = n.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = lin('#c9d6da'); y = n.new('ShaderNodeMixShader'); y.inputs[0].default_value = haze; L.new(out, y.inputs[1]); L.new(d.outputs[0], y.inputs[2]); out = y.outputs[0]
    L.new(out, n['Material Output'].inputs[0]); return m
def M(name):
    if name == 'glass': return clear_glass()
    c, r = _P[name]; return paint(name, c, r)
# ---------------------------------------------------------------- basics
def _ab(a, b): a, b = np.array(a[:2], float), np.array(b[:2], float); d = (b - a) / np.linalg.norm(b - a); return a, b, d, np.array([-d[1], d[0]]), float(np.linalg.norm(b - a))    # inward = left of a->b
def at(a, b, s, t=0.): a, b, d, n, L = _ab(a, b); return tuple(a + d * s + n * t)
def obox(name, a, b, t0, t1, z0, z1, mat=None, c='misc', s0=0., s1=None):
    a, b, d, n, L = _ab(a, b); s1 = L if s1 is None else s1; q = [a + d * s + n * t for s, t in ((s0, t0), (s1, t0), (s1, t1), (s0, t1))]
    return mesh(name, [(*p, z) for z in (z0, z1) for p in q], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat, c)
def wall(name, a, b, thick, z0, z1, holes, mat, c, cut=None, inner=None):
    a, b, d, n, L = _ab(a, b); top = z1 if cut is None else min(z1, cut); cuts = []; holes = sorted(holes); s = 0.
    def piece(s0, s1, lo, hi):
        if s1 - s0 > .004 and min(hi, top) - lo > .004:
            o = obox(name, a, b, 0, thick, lo, min(hi, top), mat, c, s0, s1)
            if inner: o.data.materials.append(inner); [setattr(p, 'material_index', 1) for p in o.data.polygons if p.normal.to_2d().dot(Vector(n)) > .9]
            if cut is not None and hi >= top: o.data.materials.append(M('cut')); k = len(o.data.materials) - 1; [setattr(p, 'material_index', k) for p in o.data.polygons if p.normal.z > .9]
    for h in holes: piece(s, h[0], z0, z1); piece(h[0], h[1], z0, h[2]); piece(h[0], h[1], h[3], z1); s = h[1]
    piece(s, L, z0, z1)
def window(name, a, b, z0, z1, bars=(), levels=(), c='misc', inset=.06, deep=.07, edge=.07, bar=.06, mat=None, glass=True, sill=None, cut=None, head=True):
    mat = mat or M('wine'); _, _, _, _, L = _ab(a, b); top = z1 if cut is None else min(z1, cut); t0, t1 = inset, inset + deep
    for s0, s1 in [(0, edge), (L - edge, L)] + [((s - bar / 2, s + bar / 2) if not isinstance(s, tuple) else (s[0] - s[1] / 2, s[0] + s[1] / 2)) for s in bars]: obox(name + ' upright', a, b, t0, t1, z0, top, mat, c, max(0, s0), min(L, s1))
    obox(name + ' foot', a, b, t0, t1, z0, z0 + edge, mat, c)
    if cut is None or z1 <= cut: obox(name + ' head', a, b, t0, t1, z1 - edge, z1, mat, c)
    for z in levels:
        if z < top: obox(name + ' level', a, b, t0, t1, z - bar / 2, z + bar / 2, mat, c)
    if glass: q = [at(a, b, s, t0 + deep / 2) for s in (.02, L - .02)]; mesh(name + ' glass', [(*q[0], z0 + .02), (*q[1], z0 + .02), (*q[1], top - .01), (*q[0], top - .01)], [(0, 1, 2, 3)], M('glass'), c)
    if sill: obox(name + ' sill', a, b, -sill, inset, z0 - .05, z0, M('white'), c)
def curtain(name, a, b, z0, z1, c='misc', inset=.25, mat=None, pleat=.15, deep=.06, tie=None, seed=0):
    """pleated cloth along a->b; tie = gathered to that side about 1 m above its foot"""
    a, b, d, n, L = _ab(a, b); r = random.Random(seed or round(abs(a[0] * 17 + a[1] * 31 + L * 7) * 100)); m = max(8, int(L / pleat * 8)); rows = 2 if not tie else 15; V = []; ph = r.random() * 6; am = [r.uniform(.6, 1.25) for _ in range(m // 8 + 2)]
    for j in range(rows):
        z = z0 + (z1 - z0) * j / (rows - 1); k = 1.
        if tie: h = (z - z0) / (z1 - z0); k = 1 - .72 * math.exp(-((h - .45) / (.17 if h < .45 else .28)) ** 2) - (.25 if h < .45 else 0) * (1 - math.exp(-((h - .45) / .17) ** 2))
        for i in range(m + 1):
            s = i / m; w = math.sin(2 * math.pi * s * L / pleat + ph) * deep * am[int(s * m) // 8] * (1 if not tie else .55 + .45 * k); q = s * L if not tie else (s * L * k if tie == 'left' else L - (1 - s) * L * k if tie == 'right' else L / 2 + (s - .5) * L * k); p = a + d * q + n * (inset + w); V.append((*p, z))
    F = [(j * (m + 1) + i, j * (m + 1) + i + 1, (j + 1) * (m + 1) + i + 1, (j + 1) * (m + 1) + i) for j in range(rows - 1) for i in range(m)]; return mesh(name, V, F, mat or M('curtain'), c, smooth=True)
def black_rail(name, pts, height=1.0, c='misc', bars='level', n=7, post=.05, step=1.15, top=.05, mat=None, low=.08):
    """railing along floor points: posts every 'step', top bar, n thin level bars or uprights every 'n' metres (when bars == 'upright')"""
    mat = mat or M('steel')
    for p, q in zip(pts[:-1], pts[1:]):
        p, q = Vector(p), Vector(q); L = (q - p).length; k = max(1, round(L / step)); u = Vector((0, 0, 1))
        for i in range(k + 1): a = p.lerp(q, i / k); tube(name + ' post', [a, a + u * height], post / 2, mat, c, True)
        tube(name + ' top', [p + u * height, q + u * height], top / 2, mat, c, True)
        if bars == 'level':
            for i in range(n): z = low + (height - low) * i / n; tube(name + ' bar', [p + u * z, q + u * z], .007, mat, c, True)
        else:
            tube(name + ' low', [p + u * low, q + u * low], .016, mat, c, True); m = max(1, round(L / n))
            for i in range(1, m): a = p.lerp(q, i / m); tube(name + ' bar', [a + u * low, a + u * height], .008, mat, c, True)
# ---------------------------------------------------------------- balcony
BAL = dict(fl=(-7.473, -5.000), fr=(7.081, -5.227), wl=(-7.44, -3.873), wr=(7.14, -4.04), z=-1.185, zb=-1.375, rl=(-7.557, -5.101, -.142), rr=(7.198, -5.335, -.123))
POSTS = (-7.05, -5.904, -4.765, -3.62, -2.474, -1.346, -.193, .953, 2.091, 3.326, 4.459, 5.598, 6.752)       # house x of the front posts
def chair_pair(name, x, y, z, turn=0, c='first', mat=None):
    """two slatted garden chairs joined by a small table, 1.5 m over all (leg positions measured on photo 0099), back towards +y when turn = 0; x, y = middle, z = floor"""
    mat = mat or picture_or('chair wood', 'timber'); t = math.radians(turn); R = lambda p: (x + p[0] * math.cos(t) - p[1] * math.sin(t), y + p[0] * math.sin(t) + p[1] * math.cos(t), z + p[2])
    def bar(p, q, w, h): tube(name, [R(p), R(q)], (w / 2, h / 2), mat, c, True)
    for s in (-1, 1):
        cx = s * .50
        for i in range(6): u = cx - .19 + .076 * i; bar((u, .08, .30), (u, .36, .93 - .012 * abs(i - 2.5)), .066, .016)          # back slats, leaning
        bar((cx - .22, .29, .74), (cx + .22, .29, .74), .045, .025); bar((cx - .22, .15, .42), (cx + .22, .15, .42), .045, .025)
        for i in range(5): v = -.31 + .088 * i; bar((cx - .22, v, .37 - .02 * i), (cx + .22, v, .37 - .02 * i), .078, .018)         # seat slats
        for e in (-.235, .235):
            bar((cx + e, -.30, .0), (cx + e, -.30, .52), .035, .06); bar((cx + e, -.30, .33), (cx + e, .36, .02), .028, .08); bar((cx + e, -.36, .53), (cx + e, .28, .53), .085, .02); bar((cx + e, .22, .26), (cx + e, .22, .53), .028, .05)
    for i in range(5): v = -.20 + .078 * i; bar((-.26, v, .46), (.26, v, .46), .066, .016)
    bar((-.72, -.29, .25), (.72, -.29, .25), .022, .07)
def picture_or(name, plain): return bpy.data.materials.get(name) or M(plain)
def stool(name, x, y, z, c='first', h=.72):
    s = M('steel'); tube(name, [(x, y, z + h - .03), (x, y, z + h)], .17, s, c, sides=20)
    for i in range(4): a = math.radians(45 + 90 * i); u, v = math.cos(a), math.sin(a); tube(name, [(x + .13 * u, y + .13 * v, z + h - .03), (x + .20 * u, y + .20 * v, z)], .012, s, c)
    for r, k in ((.175, .28), (.155, .5)):
        q = [(x + r * 1.0 * math.cos(math.radians(45 + 90 * i)), y + r * math.sin(math.radians(45 + 90 * i)), z + h * k) for i in range(5)]; tube(name, q, .009, s, c)
def balcony(c='first', chairs=True):
    B = BAL; z, zb = B['z'], B['zb']; white, tile, black, wood = M('slab'), picture_or('balcony tile', 'tile'), M('steel'), picture_or('rail wood', 'rail')
    out = [B['fl'], B['fr'], (B['wr'][0] - .02, B['wr'][1] + .3), (B['wl'][0] + .02, B['wl'][1] + .3)]; prism('balcony slab', out, zb, z - .012, white, c, turn=False)
    i = .035; prism('balcony floor', [(out[0][0] + i, out[0][1] + i), (out[1][0] - i, out[1][1] + i), (out[2][0] - i, out[2][1]), (out[3][0] + i, out[3][1])], z - .012, z, tile, c, turn=False)
    fl, fr = np.array(B['fl']), np.array(B['fr']); d = (fr - fl) / np.linalg.norm(fr - fl); o = np.array([d[1], -d[0]]); off = .045
    f = lambda x, k=off: tuple(fl + d * ((x - fl[0]) / d[0]) + o * k); top = B['rl'][2] - .05
    front = [f(x) for x in POSTS]; W = [(-7.48 - .035, y) for y in (-3.833, -4.611)]; E = [(7.081 + .045, y) for y in (-4.30, -4.93)]
    for p in front + W + E: tube('post', [(*p, zb + .045), (*p, top)], .024, black, c, True)
    for p in front: obox('bracket', (p[0] + .02, p[1]), (p[0] + .09, p[1]), -.01, .05, zb + .05, zb + .13, black, c)
    rl, rr = Vector(B['rl']), Vector(B['rr']); g = .035; a, b = Vector((rl.x + g, rl.y + g, rl.z - .025)), Vector((rr.x - g, rr.y + g, rr.z - .025)); wy, ey = -3.80, -4.02
    tube('handrail', [(a.x + .005, wy, a.z + .0), a], (.036, .025), wood, c, True); tube('handrail', [a, b], (.036, .025), wood, c, True); tube('handrail', [b, (b.x + .03, ey, b.z)], (.036, .025), wood, c, True)
    cl, cr = (-7.52, fl[1] - off), (7.081 + .045, fr[1] - off)
    for k in range(8): h = z + .035 + k * .122; tube('wire', [(-7.52, wy, h), (*cl, h), (*cr, h), (cr[0] + .01, ey, h)], .0062, black, c, sides=5)
    if chairs: chair_pair('chairs west', -6.24, -4.09, z, -1, c); chair_pair('chairs east', 6.32, -4.33, z, -1, c); stool('stool', -.28, -4.80, z, c)
# ---------------------------------------------------------------- outer walls with their measured openings (true house metres)
C1 = dict(SW=(-7.42, -3.87), SE=(7.14, -4.04), NW=(-7.07, 5.29), NE=(7.49, 5.16)); C0 = dict(SW=(-7.43, -4.155), SE=(7.27, -4.384), NW=(-7.215, .70), NE=(7.44, .70))
FZ, GZ, TOP1, TOP0 = -1.10, -4.55, 1.72, -1.375
# name: (from, to, bottom, top, [(upright, width)], [level bars]); south in house x, west and east in house y
O1 = dict(S=dict(bed2=(-6.98, -2.71, FZ, 1.25, [(-6.14, .09), (-5.30, .17), (-4.36, .17), (-3.53, .09)], []), living=(-2.29, 1.93, FZ, 1.25, [(-1.587, .18), (-.883, .18), (-.18, .18), (.523, .18), (1.227, .18)], []), bed1=(2.46, 6.72, FZ, 1.25, [(3.30, .09), (4.08, .17), (5.02, .17), (5.86, .09)], [])),
          W=dict(bunkN=(5.05, 4.38, .0, 1.05, [], []), bunkM=(4.38, 2.93, -.70, 1.05, [], []), bunkS=(2.93, 2.28, .0, 1.05, [], []), bath=(2.02, .82, .03, 1.0, [], []), bed2=(-.12, -3.60, -.95, 1.05, [(-1.0, .09), (-1.88, .09), (-2.75, .10)], [-.13])),
          E=dict(bed1=(-3.75, .42, -.85, 1.47, [(-2.87, .09), (-1.62, .09), (-.67, .09)], [-.05]), bath1=(2.25, 3.20, .0, 1.45, [], [])), N={})
O0 = dict(S=dict(bed3=(-6.96, -2.70, -4.39, -2.14, [(-6.155, .09), (-5.33, .16), (-4.36, .16), (-3.50, .09)], []), sunken=(-2.27, 1.97, GZ, -2.27, [], []), bed4=(2.60, 6.48, -4.39, -2.14, [(3.34, .09), (4.06, .16), (4.87, .16), (5.655, .09)], [])),
          W=dict(bath3=(.50, -.82, -3.12, -2.2, [], []), bed3=(-1.10, -3.58, -4.02, -1.77, [(-1.95, .09), (-2.77, .10)], [])), E=dict(bed4=(-3.62, -1.22, -3.95, -1.80, [(-2.9, .08), (-2.0, .08)], []), bath4=(-.72, .58, -3.0, -1.75, [], [])))
def _side(C, k): return {'S': (C['SW'], C['SE']), 'W': (C['NW'], C['SW']), 'E': (C['SE'], C['NE']), 'N': (C['NE'], C['NW'])}[k]
def along(C, side, v):
    """plan place of house x (south side) or house y (west, east) on the outer face: metres from the wall's left end"""
    a, b = _side(C, side); i = 0 if side in 'SN' else 1; return (v - a[i]) / (b[i] - a[i]) * float(np.linalg.norm(np.subtract(b, a)))
def hole_ends(C, side, h): a, b = _side(C, side); return at(a, b, along(C, side, h[0])), at(a, b, along(C, side, h[1]))
def _inset(C, side): return .14 if C is C0 and side == 'S' else .05
def _openings(C, O, side, c, cut, glass=True):
    a, b = _side(C, side)
    for n, h in O[side].items():
        p, q = hole_ends(C, side, h); s0 = along(C, side, h[0]); window(f'window {side} {n}', p, q, h[2], h[3], [(along(C, side, v) - s0, w) for v, w in h[4]], h[5], c, cut=cut, glass=glass and n not in ('bath', 'sunken'), inset=_inset(C, side))
def outer_walls1(c='first', cut=None, sides='SWNE', curtains=True):
    """first floor: outer walls with holes, frames, glass, curtains, the two white fins towards the balcony. cut = z at which south and west are sliced"""
    for s in sides:
        a, b = _side(C1, s); k = cut if s in 'SW' else None; wall('wall first ' + s, a, b, .23, -1.40, TOP1, [(along(C1, s, h[0]), along(C1, s, h[1]), h[2], h[3]) for h in O1[s].values()], picture_or('white wall', 'white'), c, cut=k, inner=M('inside')); _openings(C1, O1, s, c, k)
    if 'S' in sides:
        for x in (-2.468, 2.09): q = at(*_side(C1, 'S'), along(C1, 'S', x)); obox('fin', (q[0] - .118, -5.09 - .0156 * x), (q[0] + .118, -5.09 - .0156 * x), 0, 1.25, BAL['z'], min(1.70, cut) if cut is not None else 1.70, picture_or('white wall', 'white'), c)
    if 'W' in sides:
        p, q = hole_ends(C1, 'W', O1['W']['bath']); g = paint('bath glass', '#3d4c46', .35, bump=.004); obox('bath window', p, q, .09, .10, .09, .96, g, c, .03, 1.17)
        cl = picture_or('cladding', 'stone'); a, b = _side(C1, 'W'); obox('stone band W', a, b, -.03, .1, -1.60, -1.15, cl, c, 0, 4.66)
    if curtains and cut is None:
        C = lambda side, v0, v1, z0, z1, **k: curtain('curtain', at(*_side(C1, side), along(C1, side, v0)), at(*_side(C1, side), along(C1, side, v1)), z0, z1, c, **k)
        for v0, v1 in ((-.20, -.94), (-1.06, -1.82), (-1.94, -2.69), (-2.81, -3.53)): C('W', v0, v1, -.90, 1.04, inset=.20, deep=.055)
        for v0, v1 in ((5.0, 4.46), (2.86, 2.34)): C('W', v0, v1, .02, 1.04, inset=.18, deep=.045, mat=M('sheer'))
        C('W', 4.32, 3.72, -.62, 1.04, inset=.18, tie='left'); C('W', 3.58, 2.98, -.62, 1.04, inset=.18, tie='right')
        for v0, v1 in ((-6.90, -6.22), (-6.05, -5.44), (-3.44, -2.80)): C('S', v0, v1, FZ + .03, 1.2, inset=.28)
        for v0, v1 in ((2.52, 3.20), (5.0, 5.75), (5.95, 6.65)): C('S', v0, v1, FZ + .03, 1.2, inset=.28)
        C('E', -3.6, -2.95, -.8, 1.42); C('E', -.6, .3, -.8, 1.42)
def outer_walls0(c='ground', cut=None, sides='SWE', curtains=True):
    """ground floor: split-stone front, white west wall, folding timber doors (one leaf open), frames, glass, curtains"""
    for s in sides:
        a, b = _side(C0, s); b = at(a, b, along(C0, 'W', -4.125)) if s == 'W' else b; k = cut if s in 'SW' else None; m = picture_or('cladding', 'stone') if s == 'S' else picture_or('white wall', 'white'); wall('wall ground ' + s, a, b, .25, GZ - .1, TOP0, [(along(C0, s, h[0]), along(C0, s, h[1]), h[2], h[3]) for h in O0[s].values()], m, c, cut=k, inner=M('inside'))
        for n, h in O0[s].items():
            if n == 'sunken': folding_doors(c, k); continue
            p, q = hole_ends(C0, s, h); s0 = along(C0, s, h[0]); window(f'window {s} {n}', p, q, h[2], h[3], [(along(C0, s, v) - s0, w) for v, w in h[4]], h[5], c, cut=k, inset=_inset(C0, s))
    if 'W' in sides: a, b = _side(C0, 'W'); obox('window W bed3 level', a, b, .06, .13, -3.18, -3.12, M('wine'), c, along(C0, 'W', -2.80), along(C0, 'W', -3.54))
    if curtains and cut is None:
        C = lambda side, v0, v1, z0, z1, **k: curtain('curtain', at(*_side(C0, side), along(C0, side, v0)), at(*_side(C0, side), along(C0, side, v1)), z0, z1, c, **k)
        for v0, v1 in ((-1.16, -1.90), (-2.02, -2.70), (-2.84, -3.52)): C('W', v0, v1, -3.98, -1.80, inset=.21, deep=.055)
        for v0, v1 in ((-6.90, -6.26), (-6.10, -5.62), (-4.50, -3.60), (-3.44, -2.90)): C('S', v0, v1, -4.36, -2.16, inset=.36)
        for v0, v1 in ((2.68, 3.28), (4.72, 5.45), (5.72, 6.40)): C('S', v0, v1, -4.36, -2.16, inset=.36)
def folding_doors(c='ground', cut=None):
    """orange timber folding doors of the sunken lounge: four leaves closed, the last one standing open"""
    t = picture_or('door timber', 'timber'); a, b = _side(C0, 'S'); h = O0['S']['sunken']; X = lambda x: along(C0, 'S', x); z0, z1 = -4.52, h[3]; top = z1 if cut is None else min(z1, cut)
    for x0, x1 in ((h[0], h[0] + .10), (h[1] - .10, h[1])): obox('door jamb', a, b, .12, .249, z0, top, t, c, X(x0), X(x1))
    if cut is None: obox('door head', a, b, .12, .249, z1 - .13, z1, t, c, X(h[0]), X(h[1]))
    w = .69
    for i in range(4):
        x0 = -2.19 + w * i; q0, q1 = at(a, b, X(x0 + .006), .18), at(a, b, X(x0 + w - .006), .18); window('door leaf', q0, q1, z0 + .01, z1 - .14, (), (), c, inset=0, deep=.05, edge=.10, mat=t, cut=cut)
    window('door leaf open', (.98, -4.02), (1.36, -4.62), z0 + .01, z1 - .14, (), (), c, inset=0, deep=.05, edge=.10, mat=t, cut=cut)
