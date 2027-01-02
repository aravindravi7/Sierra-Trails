"""Photo and model become one: merge.py makes the finished pieces and packs them for the page. Run with venv/bin/python."""
from edges import *; import os, time
t0 = time.time(); IMG = flat().astype(np.float32); T = np.load('trees.npz'); LEAF = T['al']; clear = ndi.maximum_filter(LEAF, 5) < .05; full = np.load('work/rays-full.npz')['D']
def day(name): return np.asarray(Image.open(f'work/day-{name}.png').convert('RGBA')).astype(np.float32)
def piece(name, tol=.05, photo=True, grade=None, only=None):
    """(colour, soft edge, where the photo is used). The edge comes from the model, which is clean and straight. The colour comes from the photo wherever it shows this very surface"""
    r = day(name); a = r[..., 3] / 255; D = np.load(f'work/rays-{name}.npz')['D']; same = np.isfinite(D) & np.isfinite(full) & (np.abs(D - full) < tol); use = ndi.binary_opening(same & clear & (a > .9), iterations=1); use &= True if only is None else np.isin(np.load(f'work/rays-{name}.npz')['L'], only); rgb = np.where(a[..., None] > .02, r[..., :3] / np.maximum(a, 1e-3)[..., None], 0).clip(0, 255)
    if grade:      # the model's light set to the photo's, colour by colour: (gain, lift) per channel
        for c in range(3): rgb[..., c] = (rgb[..., c] * grade[c][0] + grade[c][1]).clip(0, 255)
    if not photo: return rgb, a, use & False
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
