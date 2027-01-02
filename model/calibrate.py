"""compares the render with photo 0099 at places where a material is seen cleanly. python calibrate.py [rounds] writes tex/gains.json; python calibrate.py show just lists"""
import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from shell import *; import shell as H, survey as S; from PIL import Image
CROP = (3900, 200, 7700, 3000); W = 1100
bl = lambda x: 8.80 + .0929 * x; zl = lambda f: f
on = lambda f, pts, d=.0: [(x, y, float(f(x, y)) + d) for x, y in pts]
U = lambda x, y: .3587 * x - .0104 * y + 4.465; Lo = lambda x, y: .3217 * x - .0182 * y + 1.115; Bl = lambda x, y: .3283 * x - .0016 * y + 4.238
P = {'white wall': [(-7.33, .05, -.6), (-7.34, .03, .3), (-7.43, -3.72, -.70), (-7.43, -3.82, -3.0), (-7.43, -3.80, -2.3), (-7.28, 1.55, -.75)], 'white south': [(-6.45, -5.02, -1.27), (-3.0, -5.07, -1.27), (.4, -5.13, -1.27), (3.9, -5.18, -1.27)],
     'roof S': on(G.zS, [(-6.6, -2.0), (-7.0, -3.6), (-.2, -1.5), (.4, -2.0), (6.2, -1.2), (-3, -5.9), (4, -5.9), (-7.1, -5.2)]), 'roof AW': on(G.zAW, [(-5.0, -3.2), (-4.4, -4.6), (-4.4, -2.6)]), 'roof BW': on(G.zBW, [(1.2, -3.2), (1.9, -4.6), (1.8, -2.4)]), 'roof WW': on(G.zWW, [(0, 9), (-1.5, 8), (.8, 6), (-.5, 7)]),
     'ridge cap': on(G.zS, [(-6, -.14), (-1, -.14), (4, -.14)], .05) + on(G.zAW, [(-3.57, -3.5)], .05) + on(G.zBW, [(2.80, -3.5)], .05), 'grey sheet': on(U, [(-7.9, -1.5), (-7.95, -3.6)]) + on(Lo, [(-8.0, -1.4), (-8.05, -3.0)]), 'blue sheet': on(Bl, [(-7.7, 4.6), (-7.7, 3.6)]), 'porch sheet': on(zPS, [(-8.35, .75), (-7.95, .9), (-8.5, 1.1)]),
     'deck': [(.95, -5.5, -4.6), (1.1, -6.1, -4.6), (.55, -5.9, -4.6), (-.15, -5.35, -4.6)], 'curtain': [(-7.26, -1.45, .6), (-7.30, -2.3, .6), (-7.26, -1.45, -.6), (-7.30, -2.3, -.6)], 'balcony tile': [(-5.0, -4.62, -1.185), (-1.0, -4.62, -1.185), (-4.2, -4.5, -1.185)], 'cladding': [(-2.58, -4.235, -3.5), (-7.20, -4.165, -3.3), (-7.20, -4.165, -2.7)], 'rubble': [(3.4, -4.34, -4.95), (4.2, -4.35, -5.0)], 'slate': [(-6.97, 7.5, -1.43), (-6.33, 7.0, -1.43), (-5.7, 7.06, -1.43)], 'lawn': [(-7.6, 3.05, -1.43), (-8.5, 2.55, -1.43), (-8.55, 1.95, -1.43)], 'blue wall': [(-7.5, 8.25, .2), (-6.5, 8.25, .2)],
     'landing floor': [(-8.0, 1.5, 1.6), (-7.9, 2.1, 1.6)], 'stair tread': [(-12.90 + .2865 * i, 1.45, -.985 + .1575 * i) for i in (3, 6, 9, 12)], 'planter brick': [(-7.6, 7.87, -1.15), (-8.2, 7.87, -1.1)], 'old stone wall': [(-8.6, .70, -1.75), (-9.0, .70, -1.8)], 'rail wood': [(-4.0, -5.17, -.15), (1.5, -5.25, -.15)]}
def px(pts):
    c = S.CAM['0099']; q = (np.array(pts) - c['C']) @ np.array(c['R']).T; f, cx, cy, _, _ = c['p']; return np.stack([(q[:, 0] / q[:, 2] * f + cx - CROP[0]), (q[:, 1] / q[:, 2] * f + cy - CROP[1])], 1) * W / (CROP[2] - CROP[0])
lin_ = lambda v: np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4)
def measure(png='check/w/cal.png', radius=None):
    r = np.asarray(Image.open(HERE + png).convert('RGBA')).astype(float) / 255; p = flat_photo('0099', CROP, W).astype(float) / 255; out = {}
    for n, pts in P.items():
        k = radius or {'white south': 1, 'gutter': 1, 'ridge cap': 2, 'balcony tile': 2, 'cladding': 3, 'white wall': 3, 'rubble': 5, 'porch sheet': 6, 'blue sheet': 6, 'deck': 5, 'slate': 8, 'lawn': 6, 'blue wall': 6, 'stair tread': 2, 'landing floor': 5, 'planter brick': 2, 'old stone wall': 5, 'rail wood': 1, 'curtain': 9}.get(n, 10); a, b = [], []
        for x, y in px(pts).round().astype(int):
            s = (slice(y - k, y + k + 1), slice(x - k, x + k + 1)); a.append(lin_(p[s][..., :3]).reshape(-1, 3).mean(0)); b.append(lin_(r[s][..., :3]).reshape(-1, 3).mean(0))
        out[n] = (np.array(a), np.array(b))
    return out
def table(m):
    for n, (a, b) in m.items(): print(f'{n:13s} photo {np.round(a.mean(0), 3)}  render {np.round(b.mean(0), 3)}  ratio {np.round(a.mean(0) / b.mean(0), 2)}   each {[round(float(v), 2) for v in (a.mean(1) / b.mean(1))]}')
if __name__ == '__main__':
    rounds = 0 if 'show' in sys.argv else int(sys.argv[1]) if len(sys.argv) > 1 else 2
    for i in range(rounds + 1):
        start(); light(); build(['roof', 'loft', 'stairs', 'first', 'ground', 'canopy', 'site']); camera('0099', W, CROP); render('check/w/cal.png', None, 10); m = measure(); table(m)
        if i == rounds: break
        for n, (a, b) in m.items():
            if n in ('white wall', 'white south', 'gutter', 'curtain', 'stair tread'): continue
            k = np.clip(np.median(a / b, 0), .1, 8); H.GAIN[n] = [round(float(v), 4) for v in np.array(H.GAIN.get(n, (1, 1, 1)))[:3] * k]
        json.dump({k: v for k, v in H.GAIN.items() if not k.startswith('rib ')}, open(HERE + 'tex/gains.json', 'w'), indent=0)
