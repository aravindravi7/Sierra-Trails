"""The lawn and the pool's edge under the outside stairs, as the OTHER drone photos show them.
Photo 0099 cannot see all of it, the stairs stand in front. Every pixel there is a known point of the measured model, so its colour is
looked up in the photos that do see that point, set to the light of 0099 with surveyed points both photos share. Writes lawn.webp
(colour, and how sure it is as transparency) on the grid of the kit pictures. Run with venv/bin/python after 'passes.py rays full site'."""
import sys, time; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from kit3d import *
from survey import *
import shell, cv2; from scipy import ndimage as ndi; from mathutils.bvhtree import BVHTree; from PIL import Image
t0 = time.time(); say = lambda *a: print(*a, round(time.time() - t0), 's', flush=True)
CROP = (3900, 0, 7700, 3000); W, H = 1900, 1500; SITE = 6; Q = 4; OUT = ['roof', 'loft', 'stairs', 'first', 'ground', 'canopy', 'site']; STUFF = ('lawn', 'pool edge', 'pool water')
R_ = np.load(HERE + 'work/rays-site.npz'); Z, M, NAMES = R_['D'], R_['M'], list(R_['mats']); LAB = np.load(HERE + 'work/rays-full.npz')['L']; c = CAM['0099']; f, cx, cy, *_ = c['p']; C0 = np.array(c['C'])
gx, gy = np.meshgrid((CROP[0] + (np.arange(W) + .5) * 2 - cx) / f, (CROP[1] + (np.arange(H) + .5) * 2 - cy) / f); d = np.stack([gx, gy, np.ones_like(gx)], -1) @ np.array(c['R']); d /= np.linalg.norm(d, axis=-1, keepdims=True); P = C0 + d * np.nan_to_num(Z)[..., None]; want = np.isfinite(Z) & np.isin(M, [NAMES.index(n) for n in STUFF if n in NAMES])
start(); shell.build(OUT); bpy.context.view_layer.update(); V, F, k = [], [], 0; dg = bpy.context.evaluated_depsgraph_get()
for o in bpy.context.scene.objects:
    if o.type != 'MESH': continue
    e = o.evaluated_get(dg); m = e.to_mesh(); m.calc_loop_triangles(); q = np.array(o.matrix_world); a = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get('co', a); V.append(a.reshape(-1, 3) @ q[:3, :3].T + q[:3, 3]); b = np.empty(len(m.loop_triangles) * 3, np.int32); m.loop_triangles.foreach_get('vertices', b); F.append(b.reshape(-1, 3) + k); k += len(m.vertices); e.to_mesh_clear()
V, F = np.concatenate(V), np.concatenate(F); tree = BVHTree.FromPolygons(V.tolist(), F.tolist(), all_triangles=True); X, _, _ = cloud(); cell = want[Q // 2::Q, Q // 2::Q]; p4 = P[Q // 2::Q, Q // 2::Q][cell]; need = f / np.linalg.norm(p4 - C0, axis=1) / 2; say('model', len(F), 'faces; points to look up', int(want.sum()))
def zbuf(n, pts, B=8, tol=.35):
    """which of the points photo n sees, judged by the surveyed points themselves"""
    cam = CAM[n]; uv, dep = project(n, pts, True); i, j = np.nan_to_num(uv[:, 0] / B, nan=-9).astype(int), np.nan_to_num(uv[:, 1] / B, nan=-9).astype(int); w, h = cam['w'] // B, cam['h'] // B; g = (i > 1) & (i < w - 2) & (j > 1) & (j < h - 2); z = np.full((h, w), 1e9, np.float32); o = np.argsort(-dep[g]); z[j[g][o], i[g][o]] = dep[g][o]; z = ndi.minimum_filter(z, 5); ok = np.zeros(len(pts), bool); ok[g] = dep[g] < z[j[g], i[g]] + tol; return uv, dep, ok, z
def view_of(n):
    """pixels per metre photo n has on the wanted points, 0 where something stands in the way"""
    cam = CAM[n]; C = np.array(cam['C']); uv, dep = project(n, p4, True); ok = np.isfinite(uv).all(1) & (uv[:, 0] > 30) & (uv[:, 1] > 30) & (uv[:, 0] < cam['w'] - 30) & (uv[:, 1] < cam['h'] - 30) & (dep > 2); r = C - p4; L = np.linalg.norm(r, axis=1); r /= L[:, None]; face = r[:, 2]; ok &= face > .12
    if ok.mean() < .03: return None
    for i in np.nonzero(ok)[0]:
        if tree.ray_cast(Vector(p4[i] + [0, 0, .03]), Vector(r[i]), float(L[i]) - .2)[0] is not None: ok[i] = False
    B = 8; z = zbuf(n, X)[3]; ok &= dep < z[np.clip(np.nan_to_num(uv[:, 1] / B), 0, z.shape[0] - 1).astype(int), np.clip(np.nan_to_num(uv[:, 0] / B), 0, z.shape[1] - 1).astype(int)] + .8 + .004 * dep; return np.where(ok, cam['p'][0] / np.maximum(dep, 1) * np.sqrt(face.clip(0, 1)), 0) if ok.mean() > .03 else None
score = {}
for n in sorted(CAM):
    v = view_of(n) if n != '0099' else None
    if v is not None: score[n] = v
say('photos that see some of it:', len(score))
def take(im, uv, how):
    k = -len(uv) % 1000; uv = np.pad(np.nan_to_num(uv, nan=-1).astype(np.float32), ((0, k), (0, 0)), constant_values=-1).reshape(-1, 1000, 2); r = cv2.remap(im, uv[..., 0], uv[..., 1], how).reshape(-1, 3).astype(np.float32); return r[:len(r) - k]
r_ = np.hypot(X[:, 0], X[:, 1]); near = X[r_ < 40]; x_ = X[(r_ < 24) & (X[:, 2] < 3)]; x_ = x_[np.random.default_rng(1).permutation(len(x_))[:60000]]; both = np.concatenate([x_, near]); u0, d0, k0, _ = zbuf('0099', both); u0, d0, k0 = u0[:len(x_)], d0[:len(x_)], k0[:len(x_)]; look = lambda n, uv, s: take(cv2.GaussianBlur(photo(n), (0, 0), s), uv, cv2.INTER_LINEAR); ref = look('0099', u0, .06 * f / np.median(d0))
def light(n):
    """per colour: the line that turns photo n's values into photo 0099's"""
    uv, dep, k, _ = zbuf(n, both); uv, dep, k = uv[:len(x_)], dep[:len(x_)], k[:len(x_)] & k0
    if k.sum() < 1500: return None
    a = look(n, uv, max(1, .06 * CAM[n]['p'][0] / np.median(dep[k]))); q = np.linspace(4, 96, 24); out = []
    for ch in range(3): x, y = a[k, ch], ref[k, ch]; g, _ = np.polyfit(np.percentile(x, q), np.percentile(y, q), 1); g = float(np.clip(g, .55, 1.8)); out.append((g, float(np.median(y - g * x))))
    return out, float(np.abs(np.stack([a[k, ch] * out[ch][0] + out[ch][1] for ch in range(3)], 1) - ref[k]).mean())
pick = sorted(score, key=lambda n: -float((np.minimum(score[n] / need, 1.6) ** .7 * (score[n] > 0)).sum()))[:16]; y0, y1, x0, x1 = [int(v) for s in ndi.find_objects(want.astype(int))[0] for v in (s.start, s.stop)]; box_ = (slice(y0, y1), slice(x0, x1)); w_ = want[box_]; A, Wt, taken = [], [], []
for n in pick:
    L = light(n)
    if L is None: continue
    curve, err = L; s = np.zeros(cell.shape, np.float32); s[cell] = score[n] / need; vis = ndi.binary_erosion((s > 0) | ~cell, np.ones((3, 3)), border_value=1) & cell; s = cv2.resize(np.where(vis, s, 0), (W, H), interpolation=cv2.INTER_LINEAR)[box_]; v = (cv2.resize(vis.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)[box_] > .6) & w_
    if v.sum() < 300: continue
    blur = float(np.median(s[v])); im = photo(n); im = cv2.GaussianBlur(im, (0, 0), blur / 2.3) if blur > 1.5 else im; col_ = take(im, project(n, P[box_][v]), cv2.INTER_CUBIC); a = np.full((*w_.shape, 3), np.nan, np.float32); a[v] = np.stack([col_[:, k] * curve[k][0] + curve[k][1] for k in range(3)], 1); wt = np.minimum(s, 1.25) ** 2 * (ndi.distance_transform_edt(v) / 12).clip(0, 1) / (1 + (err / 14) ** 2); wt[~v] = 0; A.append(a); Wt.append(wt.astype(np.float32)); taken.append((n, round(err, 1), round(float(v.sum() / w_.sum()), 2)))
say('used (photo, light error, share seen):', taken); A, Wt = np.stack(A), np.stack(Wt)
with np.errstate(all='ignore'): m = np.stack([cv2.GaussianBlur(np.nan_to_num(a), (0, 0), 3) / np.maximum(cv2.GaussianBlur((w > 0).astype(np.float32), (0, 0), 3), .05)[..., None] for a, w in zip(A, Wt)]); mid = np.nanmedian(np.where(Wt[..., None] > 0, m, np.nan), 0)
trust = np.exp(-(np.nan_to_num(np.abs(m - mid).max(-1), nan=99) / 24) ** 2); w = (Wt * trust) ** 3; rgb = (np.nan_to_num(A) * w[..., None]).sum(0) / np.maximum(w.sum(0), 1e-12)[..., None]; conf = (Wt * trust).max(0); R, K = np.zeros((H, W, 3), np.uint8), np.zeros((H, W), np.float32); R[box_] = rgb.clip(0, 255); K[box_] = conf; Image.fromarray(np.dstack([R, (K.clip(0, 1) * 255).astype(np.uint8)])).save(HERE + 'lawn.webp')
o = np.zeros((*w_.shape, 3), np.uint8); o[:] = (255, 0, 200); o[conf > .02] = R[box_][conf > .02]; b_ = cv2.resize(photo('0099')[CROP[1]:CROP[3], CROP[0]:CROP[2]], (W, H), interpolation=cv2.INTER_AREA)[box_]; Image.fromarray(np.concatenate([b_, o], 1)).save(HERE + 'check/yard.jpg', quality=90); say('done', box_)
