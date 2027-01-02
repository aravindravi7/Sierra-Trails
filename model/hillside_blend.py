"""Finish the empty hillside. Gaps that no photo sees are patched with whole pieces of the real hillside nearby, then everything is blended into photo 0099.
hillside_blend.py [alpha.png of the house at half size over the crop]"""
import sys, time; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from survey import *
from scipy import ndimage as ndi
t0 = time.time(); D = np.load('plate_fill.npz'); fill, got, M = D['fill'].astype(np.float32), D['got'], D['M'] > 0; h, w = M.shape; CROP = (3900, 0, 7700, 3000); S = 2
base = cv2.resize(photo('0099')[CROP[1]:CROP[3], CROP[0]:CROP[2]], (w, h), interpolation=cv2.INTER_AREA).astype(np.float32)
if len(sys.argv) > 1: M = np.asarray(Image.open(sys.argv[1]).convert('L')) > 20; M = ndi.binary_dilation(M, iterations=6)
low = lambda a, s: cv2.GaussianBlur(a.astype(np.float32), (0, 0), s)
def area(*p): m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.array(p, np.int32)], 1); return m > 0
LINE = [(0, 790), (130, 742), (283, 702), (429, 652), (500, 632), (640, 606), (760, 600), (960, 606), (1200, 640), (1240, 800), (1330, 880), (1500, 1000), (1660, 1000)]; land = area((0, 0), (1900, 0), (1900, 1000), *LINE[::-1])
ok = got & land; ok[area((230, 395), (420, 430), (700, 470), (830, 520), (960, 600), (960, 660), (480, 700), (200, 730))] = False   # smeared: the steep cut behind the back wing
ok[area((690, 470), (960, 480), (990, 620), (680, 620))] = False; ok[area((775, 250), (925, 262), (950, 335), (885, 350), (800, 312))] = False
im = base.copy(); k = M & ok; im[k] = fill[k]; known = ~M | ok
def membrane(vals, fixed, where, it=500):
    """spread the values known on `fixed` smoothly over `where`"""
    f = 6; hh, ww = h // f, w // f; a = lambda x: cv2.resize(x.astype(np.float32), (ww, hh), interpolation=cv2.INTER_AREA); k = a(fixed); v = a(np.where(fixed[..., None], vals, 0)) / np.maximum(k, .02)[..., None]; fx = k > .25; u = np.zeros_like(v)
    for s in (60, 30, 15, 7): g = np.stack([ndi.gaussian_filter(np.where(fx, v[..., c], 0), s) for c in range(3)], -1) / (ndi.gaussian_filter(fx.astype(float), s) + 2e-3)[..., None]; u = np.where(fx[..., None], v, g)
    for _ in range(it): u = np.where(fx[..., None], v, (np.roll(u, 1, 0) + np.roll(u, -1, 0) + np.roll(u, 1, 1) + np.roll(u, -1, 1)) / 4)
    return cv2.resize(u.astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
mean = lambda a, m, s: low(np.where(m[..., None], a, 0), s) / np.maximum(low(m, s), .03)[..., None]
# 1. brightness: what the other photos gave is shifted to meet photo 0099 along the edge of the house
rim = M & ok & (ndi.distance_transform_edt(M) < 14) & (ndi.distance_transform_edt(land) > 20); diff = (mean(base, ~M & land, 9) - mean(fill, ok & M, 9)).clip(-55, 55); corr = membrane(diff, rim, M); fade = (ndi.distance_transform_edt(M) / 200).clip(0, 1)[..., None]; im[k] = (fill + corr * (1 - .55 * fade))[k]
# 2. gaps: for each, the best matching whole piece of hillside, moved over and blended
need = M & land & ~ok; lab, n = ndi.label(ndi.binary_dilation(need, iterations=2) & M & land);
big = [c for c in range(1, n + 1) if (lab == c).sum() > 20000]; B = np.isin(lab, big); lab[B] = 0
wide = cv2.resize(photo('0099')[0:3000, 2700:5000], (1150, 1500), interpolation=cv2.INTER_AREA).astype(np.float32)   # half size, its x = 600 is the crop's x = 0
idx = ndi.distance_transform_edt(~(known & land & ~B), return_distances=False, return_indices=True); smooth = low(im[tuple(idx)], 14); im[B] = smooth[B]; cover = np.zeros((h, w, 1), np.float32); lay = np.zeros((h, w, 3), np.float32)
# whole pieces of the same rock face, some mirrored: (from x, y, width, height) -> (to x, y)
for sx, sy, ww, hh, flip, dx, dy in ((90, 330, 290, 385, 0, 205, 330), (330, 330, 300, 385, 0, 425, 330), (560, 340, 270, 310, 1, 660, 345), (300, 360, 220, 290, 1, 840, 375)):
    s = wide[sy:sy + hh, sx:sx + ww]; s = s[:, ::-1] if flip else s; hh, ww = s.shape[:2]; hh, ww = min(hh, h - dy), min(ww, w - dx); e = np.zeros((hh + 2, ww + 2)); e[1:-1, 1:-1] = 1; e = (ndi.distance_transform_edt(e)[1:-1, 1:-1] / 46).clip(0, 1); noise = low(np.random.default_rng(sx).normal(0, 1, (hh, ww)), 9); e = (e * 1.9 - .45 + noise * 2.2 * (e < .98)).clip(0, 1)[..., None]
    p = (slice(dy, dy + hh), slice(dx, dx + ww)); lay[p] = lay[p] * (1 - e) + s[:hh, :ww] * e; cover[p] = np.maximum(cover[p], e)
e = (ndi.distance_transform_edt(ndi.binary_dilation(B, iterations=10)) / 20).clip(0, 1)[..., None] * cover; ring = ndi.binary_dilation(B, iterations=14) & ~B & known & land; d = (mean(im, ring, 12) - mean(lay, ring & (cover[..., 0] > .5), 12)).clip(-34, 34); u = membrane(d, ring & (cover[..., 0] > .5), B, 300); im = np.where((e > 0) & land[..., None], im * (1 - e) + (lay + u * .7) * e, im)
rng = np.random.default_rng(5); good = known & land & ~ndi.binary_dilation(need, iterations=3)
objs = ndi.find_objects(lab); pure = good.copy()
for c, sl in enumerate(objs, 1):
    if sl is None: continue
    m = lab == c; A = int(m.sum())
    if A < 30: continue
    y0, y1, x0, x1 = max(0, sl[0].start - 12), min(h, sl[0].stop + 12), max(0, sl[1].start - 12), min(w, sl[1].stop + 12); mm = m[y0:y1, x0:x1]; ring = ndi.binary_dilation(mm, iterations=9) & ~mm & good[y0:y1, x0:x1]
    if ring.sum() < 20: print('alone', c); continue
    tgt = low(im[y0:y1, x0:x1], 1.5); best = None
    far = 260 if A > 6000 else 150
    for dy, dx in rng.integers(-far, far + 1, (2600, 2)) * np.array([1, 2 if A > 6000 else 1]):
        a, b = y0 + dy, x0 + dx
        if a < 0 or b < 0 or a + mm.shape[0] > h or b + mm.shape[1] > w: continue
        g = pure[a:a + mm.shape[0], b:b + mm.shape[1]]
        if not g[mm].all() or g[ring].mean() < .9: continue
        s = im[a:a + mm.shape[0], b:b + mm.shape[1]]; e = s[ring] - tgt[ring]; e = np.abs(e - e.mean(0) * .6).mean() + .01 * (abs(dx) + abs(dy)) * .2 + abs(e.mean(0)).mean() * .25
        if best is None or e < best[0]: best = (e, dy, dx)
    if best is None: print('no piece for', c, A, (x0, y0, x1, y1)); idx = ndi.distance_transform_edt(~(good & ~m), return_distances=False, return_indices=True); im[m] = low(im[tuple(idx)], 2)[m]; continue
    e, dy, dx = best; s = im[y0 + dy:y1 + dy, x0 + dx:x1 + dx].copy(); d = mean(im[y0:y1, x0:x1], ring, 5) - mean(s, ring, 5); full = np.zeros((h, w), bool); full[y0:y1, x0:x1] = ring; dv = np.zeros((h, w, 3), np.float32); dv[y0:y1, x0:x1] = d.clip(-50, 50); u = membrane(dv, full, m, 260)[y0:y1, x0:x1]
    al = (ndi.distance_transform_edt(ndi.binary_dilation(mm, iterations=4)) / 8).clip(0, 1)[..., None]; al[~(mm | ring)] = 0; im[y0:y1, x0:x1] = im[y0:y1, x0:x1] * (1 - al) + (s + u) * al; good |= m; 0 and print('gap', c, A, 'px moved from', (dx, dy), 'error', round(e, 1))
a = low(M, 1.5)[..., None]; im = base * (1 - a) + im * a; rest = M & ~land; im[rest & ~got] = (74, 72, 66); im[rest & got] = fill[rest & got]
Image.fromarray(im.clip(0, 255).astype(np.uint8)).save('hillside.webp'); Image.fromarray(im.clip(0, 255).astype(np.uint8)).crop((0, 0, 1800, 1100)).save('check/plate3.jpg', quality=88); print(round(time.time() - t0), 's')
