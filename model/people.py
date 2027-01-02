"""Scale figures for the villa, moulded in one colour like the people in an architect's model. House metres; 1.70 m tall unless said."""
import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from kit3d import *
V3 = Vector
def _ball(V, F, p, r, sc=(1, 1, 1), rot=None, n=10):
    k = len(V); p = V3(p)
    for i in range(n + 1):
        a = math.pi * i / n
        for j in range(2 * n): b = math.pi * j / n; q = V3((math.sin(a) * math.cos(b) * sc[0], math.sin(a) * math.sin(b) * sc[1], math.cos(a) * sc[2])) * r; V.append(p + (rot @ q if rot else q))
    for i in range(n):
        for j in range(2 * n): F.append((k + i * 2 * n + j, k + i * 2 * n + (j + 1) % (2 * n), k + (i + 1) * 2 * n + (j + 1) % (2 * n), k + (i + 1) * 2 * n + j)[::-1])
def _limb(V, F, a, b, r0, r1, n=14):
    a, b = V3(a), V3(b); _ball(V, F, a, r0); _ball(V, F, b, r1); d = (b - a).normalized(); u = d.cross(V3((0, 0, 1))); u = V3((1, 0, 0)) if u.length < .05 else u.normalized(); w = u.cross(d); k = len(V)
    for p, r in ((a, r0), (b, r1)): V += [p + u * (r * math.cos(2 * math.pi * i / n)) + w * (r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    F += [(k + i, k + (i + 1) % n, k + n + (i + 1) % n, k + n + i) for i in range(n)] + [tuple(range(k + n - 1, k - 1, -1)), tuple(range(k + n, k + 2 * n))]
STAND = dict(spine=(0, .02, 1), la=((-.25, .05, -1), (-.10, .25, -1)), ra=((.25, .05, -1), (.10, .25, -1)), ll=((-.10, .05, -1), (-.03, -.03, -1)), rl=((.12, .0, -1), (.03, -.05, -1)), look=(0, 1, 0))
POSES = dict(stand=STAND,
  cheer=dict(STAND, la=((-.55, .1, .85), (-.25, .1, 1)), ra=((.5, .15, .85), (.35, .1, 1)), ll=((-.22, .0, -1), (-.06, 0, -1)), rl=((.22, .0, -1), (.06, 0, -1))),
  hips=dict(STAND, la=((-.75, -.1, -.75), (.75, .25, -.45)), ra=((.28, .0, -1), (.06, .2, -1)), rl=((.2, .1, -1), (.02, 0, -1))),
  talk=dict(STAND, ra=((.3, .2, -1), (.1, 1, .25)), la=((-.3, .1, -1), (.15, .9, -.1))),
  lean=dict(spine=(0, .38, 1), la=((-.2, .75, -.8), (.25, .9, .05)), ra=((.2, .75, -.8), (-.25, .9, .05)), ll=((-.12, -.1, -1), (-.02, .02, -1)), rl=((.16, .25, -1), (.0, -.35, -1)), look=(0, 1, -.25)),
  sit=dict(spine=(0, -.12, 1), la=((-.25, .3, -1), (.1, 1, -.1)), ra=((.25, .3, -1), (-.1, 1, -.1)), ll=((-.12, 1, .04), (-.02, .06, -1)), rl=((.14, 1, .04), (.02, .2, -1)), look=(0, 1, 0)),
  sitback=dict(spine=(0, -.42, 1), la=((-.45, -.1, -1), (-.2, .8, -.25)), ra=((.45, -.1, -1), (.2, .8, -.25)), ll=((-.15, 1, .12), (-.03, .5, -1)), rl=((.15, 1, .1), (.03, .7, -1)), look=(0, 1, .05)),
  edge=dict(spine=(0, -.3, 1), la=((-.35, -.55, -1), (-.1, -.25, -1)), ra=((.35, -.55, -1), (.1, -.25, -1)), ll=((-.12, 1, -.05), (-.02, .12, -1)), rl=((.14, 1, -.05), (.02, .3, -1)), look=(0, 1, .1)),
  water=dict(spine=(0, .05, 1), la=((-.95, .35, -.18), (-.55, .95, .02)), ra=((.95, .35, -.18), (.55, .95, .02)), ll=((-.1, .1, -1), (-.03, 0, -1)), rl=((.1, .1, -1), (.03, 0, -1)), look=(0, 1, 0)),
  splash=dict(spine=(0, .0, 1), la=((-.7, .2, .75), (-.3, .1, 1)), ra=((.75, .3, .6), (.4, .2, 1)), ll=((-.1, .1, -1), (-.03, 0, -1)), rl=((.1, .1, -1), (.03, 0, -1)), look=(0, 1, .15)),
  walk=dict(spine=(0, .06, 1), la=((-.15, .5, -1), (0, .8, -.7)), ra=((.15, -.45, -1), (.05, .1, -1)), ll=((-.06, -.35, -1), (0, -.55, -1)), rl=((.06, .48, -1), (0, .05, -1)), look=(0, 1, 0)),
  run=dict(spine=(0, .22, 1), la=((-.3, .8, -.5), (.1, .7, .9)), ra=((.3, -.9, -.6), (0, .5, -1)), ll=((-.05, -.75, -1), (0, -1, -.25)), rl=((.05, 1, -.35), (0, -.25, -1)), look=(0, 1, .05)),
  play=dict(spine=(.12, .1, 1), la=((-.6, .5, -.3), (-.3, .9, .1)), ra=((.45, .1, .9), (.05, .35, 1)), ll=((-.25, .2, -1), (-.05, -.2, -1)), rl=((.28, -.25, -1), (.05, -.3, -1)), look=(0, 1, .4)),
  climb=dict(spine=(0, .16, 1), la=((-.25, .6, -.7), (-.25, .9, .1)), ra=((.2, -.2, -1), (.05, .5, -1)), ll=((-.05, -.25, -1), (0, -.35, -1)), rl=((.05, .8, -.6), (0, -.05, -1)), look=(0, 1, .15)),
  wave=dict(STAND, ra=((.75, .1, .55), (.15, .1, 1)), la=((-.3, .05, -1), (-.05, .3, -1))))
def figure(name, at, turn=0, pose='stand', kind='man', h=1.70, c='people', colour='#ffc21f', seat=None):
    """at = where the feet stand (or, for sitting poses, the front edge of the seat at seat height). turn: 0 faces north, 90 west, 180 south"""
    P = POSES[pose]; kid = kind == 'kid'; L = dict(torso=.50, ua=.285, fa=.245, hand=.10, th=.43, sh=.42, foot=.2); N = lambda v: V3(v).normalized(); V, F = [], []; w = .92 if kind == 'woman' else 1.
    pel = V3((0, 0, 0)); sp = N(P['spine']); che = pel + sp * .34; neck = pel + sp * L['torso']; side = V3((1, 0, 0)); fwd = side.cross(sp) * -1
    q = 1.06 if kind == 'man' else .96; _limb(V, F, pel + V3((0, 0, .0)), pel + sp * .24, .142 * q, .136 * q); _ball(V, F, che, .17, (1.04 * w, .78, 1.08)); _ball(V, F, pel, .155, (1.12, .88, .8)); _limb(V, F, neck - sp * .05, neck + sp * .05, .058, .054)
    hd = neck + sp * .155 + fwd * .02; lk = N(P['look']); big = 1.22 if kid else 1.06; _ball(V, F, hd, .098 * big, (.84, .98, 1.16)); _ball(V, F, hd - lk * .034 + V3((0, 0, .036)), .112 * big, (.92, .98, .98))          # head, hair
    if kind == 'woman': _limb(V, F, hd - lk * .06, neck - lk * .075 - sp * .04, .085, .05)
    for s, arm, leg in ((-1, 'la', 'll'), (1, 'ra', 'rl')):
        sh = neck - sp * .055 + side * s * .175 * w; _limb(V, F, neck - sp * .03, sh, .06, .062 * w); a, b = N(P[arm][0]), N(P[arm][1]); el = sh + a * L['ua']; ha = el + b * L['fa']; _limb(V, F, sh, el, .056 * w, .043); _limb(V, F, sh, sh + a * L['ua'] * .6, .076 * w, .07 * w); _limb(V, F, el, ha, .042, .033); _limb(V, F, ha, ha + b * L['hand'], .036, .026)
        hp = pel + side * s * .085 + V3((0, 0, -.03)); a, b = N(P[leg][0]), N(P[leg][1]); kn = hp + a * L['th']; an = kn + b * L['sh']; _limb(V, F, hp, kn, .088, .062 if kind != 'man' else .07); _limb(V, F, kn, an, .057, .038); toe = V3((s * .03, 1, 0)).normalized(); toe = toe if abs(b.z) > .5 else V3((0, 0, -1)); _limb(V, F, an + V3((0, 0, -.03)) - toe * .03, an + toe * .16 + V3((0, 0, -.05)), .04, .032)
        if kind == 'man': _limb(V, F, hp, hp + a * L['th'] * .8, .105, .098)       # shorts
    if kind == 'woman' and pose not in ('sit', 'sitback', 'edge', 'water', 'splash', 'run'):       # a dress
        n = 20; k = len(V); 
        for z, r in ((.04, .13), (-.18, .18), (-.48, .235)): V += [pel + V3((r * math.cos(2 * math.pi * i / n), r * .82 * math.sin(2 * math.pi * i / n), z)) for i in range(n)]
        F += [(k + j * n + i, k + (j + 1) * n + i, k + (j + 1) * n + (i + 1) % n, k + j * n + (i + 1) % n) for j in range(2) for i in range(n)] + [tuple(range(k, k + n)), tuple(range(k + 3 * n - 1, k + 2 * n - 1, -1))]
    scale = h / 1.70; seated = pose in ('sit', 'sitback', 'edge'); low = V3((0, -.12, -.135)) if seated else V3((0, 0, min(v.z for v in V))); R = Matrix.Rotation(math.radians(turn), 3, 'Z'); pts = [V3(at) + R @ ((v - low) * scale) for v in V]
    o = mesh(name, pts, F, paint('figure ' + colour, colour, .48), c, smooth=True); m = o.modifiers.new('one', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = .011 * scale; m.use_smooth_shade = True; m = o.modifiers.new('soft', 'SMOOTH'); m.factor = .5; m.iterations = 5; return o
if __name__ == '__main__':
    import time; t = time.time(); start(); daylight(); g = paint('floor', '#8a6a52', .8); mesh('ground', [(-6, -3, 0), (6, -3, 0), (6, 3, 0), (-6, 3, 0)], [(0, 1, 2, 3)], g, 'people')
    for i, (p, k) in enumerate((('stand', 'man'), ('cheer', 'woman'), ('hips', 'man'), ('talk', 'woman'), ('lean', 'man'), ('walk', 'woman'), ('run', 'kid'), ('play', 'man'), ('climb', 'woman'), ('wave', 'kid'))): figure(p, (-4.3 + i * .95, 0, 0), 150, p, k, 1.72 if k == 'man' else 1.62 if k == 'woman' else 1.2)
    for i, (p, k) in enumerate((('sit', 'man'), ('sitback', 'woman'), ('edge', 'woman'), ('water', 'man'), ('splash', 'kid'))): box('seat', -4.6 + i * 1.4, -4.0 + i * 1.4, -2.0, -1.4, 0, .45, g, 'people', turn=False) if i < 3 else None; figure(p, (-4.3 + i * 1.4, -2.0, .45) if i < 3 else (-4.3 + i * 1.4, -2, -.9 if k == 'man' else -.6), 180, p, k, 1.72 if k == 'man' else 1.62 if k == 'woman' else 1.2)
    s = bpy.context.scene; d = bpy.data.cameras.new('c'); d.type = 'PERSP'; d.lens = 60; o = bpy.data.objects.new('c', d); s.collection.objects.link(o); s.camera = o; e = Vector((-5.5, -13, 7.2)); o.location = e; o.rotation_euler = (Vector((0, -.6, .6)) - e).to_track_quat('-Z', 'Y').to_euler(); s.render.resolution_x, s.render.resolution_y = 1400, 640; render('check/people.png', spp=20); print(round(time.time() - t), 's')
