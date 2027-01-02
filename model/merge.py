"""Photo and model become one: merge.py makes the finished pieces and packs them for the page. Run with venv/bin/python."""
from edges import *; import os, time
t0 = time.time(); IMG = flat().astype(np.float32); T = np.load('trees.npz'); LEAF = T['al']; clear = ndi.maximum_filter(LEAF, 5) < .05; full = np.load('work/rays-full.npz')['D']
def day(name): return np.asarray(Image.open(f'work/day-{name}.png').convert('RGBA')).astype(np.float32)
def far(a, s):
    """blur of any width; wide ones are done on a small copy"""
    f = max(1, int(s // 8)); return cv2.GaussianBlur(a, (0, 0), s) if f == 1 else cv2.resize(cv2.GaussianBlur(cv2.resize(a, (W // f, H // f), interpolation=cv2.INTER_AREA), (0, 0), s / f), (W, H), interpolation=cv2.INTER_LINEAR)
BROAD = ('slate', 'lawn', 'pool edge', 'pool water', 'blue wall', 'concrete', 'planter brick', 'planter brick dark', 'earth', 'old stone wall', 'field stone')   # surfaces, not things
def settle(rgb, use, name):
    """the same wall, paving or lawn is often half photo, half model: the model's half is led into the colours of the photo's, material by material, so that no seam shows"""
    R = np.load(f'work/rays-{name}.npz'); mat = R['M']; inner = ndi.binary_erosion(use, iterations=4); rgb = rgb.astype(np.float32).copy(); blur = cv2.GaussianBlur(IMG, (0, 0), 3); leafy = (blur[..., 1] > blur[..., 0] + 5) & (blur[..., 1] > blur[..., 2] + 5)
    for i in np.unique(mat[mat >= 0]):
        m = mat == i; k = m & inner & (~leafy | (str(R['mats'][i]) in ('lawn', 'pool water')))
        if k.sum() > 200: mid = np.median((IMG - rgb)[k], 0); k &= np.abs(blur - cv2.GaussianBlur(rgb, (0, 0), 3) - mid).max(-1) < 40   # a leaf or a hose over it does not count
        k = k.astype(np.float32)
        if str(R['mats'][i]) not in BROAD or k.sum() < 200 or (m & ~use).sum() < 30: continue
        d = (IMG - rgb).astype(np.float32) * k[..., None]; num, den = np.zeros_like(d), np.zeros((H, W), np.float32)
        for s in (5, 10, 20, 40, 80, 160, 320): w = s ** -1.2; num += far(d, s) * w; den += far(k, s) * w
        mid = np.median((IMG - rgb)[k > 0], 0); rgb[m] += ((num + mid * 1e-5) / (den + 1e-5)[..., None]).clip(-70, 70)[m]
    return rgb.clip(0, 255)
def patch(img, good, where, reach=150, seed=3, tries=900):
    """small gaps in a lawn or a wall are filled with whole pieces of the same surface from nearby"""
    img = img.copy(); gap = where & ~good; rng = np.random.default_rng(seed); lab, n = ndi.label(ndi.binary_dilation(gap, iterations=2) & where); cells = np.where(lab > 0, lab * 10000 + (np.arange(H)[:, None] // 34) * 100 + np.arange(W)[None] // 34, 0); left = 0
    for c in np.unique(cells[cells > 0]):
        m = cells == c; ys, xs = np.nonzero(m); y0, y1, x0, x1 = max(0, ys.min() - 6), min(H, ys.max() + 7), max(0, xs.min() - 6), min(W, xs.max() + 7); mm = m[y0:y1, x0:x1]; ring = ndi.binary_dilation(mm, iterations=5) & ~mm & good[y0:y1, x0:x1]; best = None
        for dy, dx in rng.integers(-reach, reach + 1, (tries, 2)):
            a, b = y0 + dy, x0 + dx
            if a < 0 or b < 0 or a + mm.shape[0] > H or b + mm.shape[1] > W: continue
            g = good[a:a + mm.shape[0], b:b + mm.shape[1]] & where[a:a + mm.shape[0], b:b + mm.shape[1]]
            if g[mm].mean() < .995: continue
            e = float(np.abs(img[a:a + mm.shape[0], b:b + mm.shape[1]][ring & g] - img[y0:y1, x0:x1][ring & g]).mean()) if (ring & g).sum() > 8 else 30.
            if best is None or e < best[0]: best = (e, a, b)
        if best is None: left += 1; continue
        _, a, b = best; al = cv2.GaussianBlur(ndi.binary_dilation(mm, iterations=1).astype(np.float32), (0, 0), 1.3)[..., None]; al[mm] = 1; al[~(mm | ring)] = 0; img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - al) + img[a:a + mm.shape[0], b:b + mm.shape[1]] * al; good = good | m
    return img, left
def quilt(src, where, size=64, step=40, seed=11, tries=260):
    """a large area laid from pieces of a real surface: each piece is the one that fits best to what already lies there, with a torn edge"""
    rng = np.random.default_rng(seed); out = np.zeros((H, W, 3), np.float32); done = np.zeros((H, W), np.float32); ys, xs = np.nonzero(where); hs, ws = src.shape[:2]; yy, xx = np.mgrid[0:size, 0:size]; r = np.minimum.reduce([yy, xx, size - 1 - yy, size - 1 - xx]) / (size / 2)
    for y in range(ys.min() - size // 2, ys.max() + 1, step):
        for x in range(xs.min() - size // 2, xs.max() + 1, step):
            a, b = max(0, y), max(0, x); c, d = min(H, y + size), min(W, x + size)
            if c <= a or d <= b or not where[a:c, b:d].any(): continue
            sl = (slice(a, c), slice(b, d)); k = done[sl] > .5; best = None; part = (slice(a - y, c - y), slice(b - x, d - x))
            for sy, sx in np.stack([rng.integers(0, hs - size, tries), rng.integers(0, ws - size, tries)], 1):
                p = src[sy:sy + size, sx:sx + size][part]; e = float(np.abs(p[k][::3] - out[sl][k][::3]).mean()) if k.sum() > 60 else float(rng.random())
                if best is None or e < best[0]: best = (e, p)
            t = cv2.GaussianBlur(rng.normal(0, 1, (size, size)).astype(np.float32), (0, 0), 3); t = (r * 3.2 - .55 + t / t.std() * .28).clip(0, 1).astype(np.float32)[part]; t = np.where(done[sl] > .5, t, 1)[..., None]; out[sl] = out[sl] * (1 - t) + best[1] * t; done[sl] = 1
    return out
def piece(name, tol=.05, photo=True, grade=None, only=None, blend=False, veto=None):
    """(colour, soft edge, where the photo is used). The edge comes from the model, which is clean and straight. The colour comes from the photo wherever it shows this very surface"""
    r = day(name); a = r[..., 3] / 255; D = np.load(f'work/rays-{name}.npz')['D']; same = np.isfinite(D) & np.isfinite(full) & (np.abs(D - full) < tol); use = ndi.binary_opening(same & clear & (a > .9), iterations=1); use &= True if veto is None else ~veto; use &= True if only is None else np.isin(np.load(f'work/rays-{name}.npz')['L'], only); rgb = np.where(a[..., None] > .02, r[..., :3] / np.maximum(a, 1e-3)[..., None], 0).clip(0, 255)
    if grade:      # the model's light set to the photo's, colour by colour: (gain, lift) per channel
        for c in range(3): rgb[..., c] = (rgb[..., c] * grade[c][0] + grade[c][1]).clip(0, 255)
    if not photo: return rgb, a, use & False
    if blend: rgb = settle(rgb, use, name)
    # photo colours stop three pixels short of the edge and are drawn out to it, so that nothing from behind comes along
    core = ndi.binary_erosion(use, iterations=3); k = ndi.distance_transform_edt(~core, return_distances=False, return_indices=True); d = ndi.distance_transform_edt(~core); near = d < 7; drawn = IMG[k[0], k[1]]; w = np.where(core, 1, np.where(near & ndi.binary_dilation(use, iterations=2), (1 - (d - 4.5).clip(0, 2.5) / 2.5), 0)); w = cv2.GaussianBlur(w.astype(np.float32), (0, 0), .8)[..., None]; out = np.where(core[..., None], IMG, drawn) * w + rgb * (1 - w); return out, a, use
def fit_grade(names):
    """how the model's daylight differs from the photo's, measured where both show the same surface"""
    X, Y = [], []
    for name in names:
        r = day(name); a = r[..., 3] / 255; D = np.load(f'work/rays-{name}.npz')['D']; m = ndi.binary_erosion(np.isfinite(D) & np.isfinite(full) & (np.abs(D - full) < .05) & clear & (a > .98), iterations=5); m[::1, ::1] &= True; X.append(cv2.GaussianBlur(r[..., :3], (0, 0), 4)[m]); Y.append(cv2.GaussianBlur(IMG, (0, 0), 4)[m])
    X, Y = np.concatenate(X), np.concatenate(Y); g = []
    for c in range(3): q = np.linspace(5, 95, 31); x, y = np.percentile(X[:, c], q), np.percentile(Y[:, c], q); k, b = np.polyfit(x, y, 1); k = float(np.clip(k, .75, 1.3)); g.append((round(k, 3), round(float(np.median(y - k * x)), 1)))
    return g
def rgba(rgb, al): return np.dstack([rgb.clip(0, 255), (al * 255).clip(0, 255)]).astype(np.uint8)
def over(*layers):
    """layers from back to front, each (rgb, alpha)"""
    c = np.zeros((H, W, 3), np.float32); a = np.zeros((H, W), np.float32)
    for rgb, al in layers: al3 = al[..., None]; n = al + a * (1 - al); c = np.where(n[..., None] > 1e-4, (rgb * al3 + c * (a * (1 - al))[..., None]) / np.maximum(n, 1e-4)[..., None], 0); a = n
    return c, a
