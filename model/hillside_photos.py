import sys, time; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from survey import *
from scipy import ndimage as ndi
t0 = time.time(); D = np.load('plate_pos.npz'); P = D['P'].astype(float); h, w = P.shape[:2]; X, C, N = cloud(); CROP = (3900, 0, 7700, 3000); S = 2
# the house as dense points, so that it blocks the view in the other photos too
def quad(a, b, c, d, n=260): s, t = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, n)); a, b, c, d = map(np.array, (a, b, c, d)); return ((a * (1 - s[..., None]) + b * s[..., None]) * (1 - t[..., None]) + (d * (1 - s[..., None]) + c * s[..., None]) * t[..., None]).reshape(-1, 3)
R0, R1 = (-8.99, 0, 7.25), (8.99, 0, 7.23)
solid = np.concatenate([quad(R0, R1, (7.0, -6.23, 1.07), (-7.45, -6.22, 1.05)), quad(R0, R1, (7.2, 6.29, 1.2), (-7.24, 6.29, 1.2)), quad((1.9, 0, 7), (1.9, 11.5, 7), (-3.1, 9.9, 1.4), (-3.1, 5, 1.4)), quad((1.9, 0, 7), (1.9, 11.5, 7), (6.9, 9.9, 1.4), (6.9, 5, 1.4)), quad((-7.13, -4, -4.6), (7.38, -4, -4.6), (7.38, -4, 2), (-7.13, -4, 2)), quad((-7.13, -4, -4.6), (-7.13, 5.2, -1.4), (-7.13, 5.2, 2), (-7.13, -4, 2)), quad((7.38, -4, -4.6), (7.38, 5.2, -1.4), (7.38, 5.2, 2), (7.38, -4, 2)), quad((-7.13, 5.2, -1.4), (7.38, 5.2, -1.4), (7.38, 5.2, 2), (-7.13, 5.2, 2))])
ALL = np.concatenate([X, solid]); B = 8
base = photo('0099')[CROP[1]:CROP[3], CROP[0]:CROP[2]].astype(np.float32); base = cv2.resize(base, (w, h), interpolation=cv2.INTER_AREA)
# where the house is in 0099 (rough outline for now)
uvh = (project('0099', solid) - [CROP[0], CROP[1]]) / S; M = np.zeros((h, w), np.uint8); i, j = np.nan_to_num(uvh[:, 0], nan=-9).astype(int), np.nan_to_num(uvh[:, 1], nan=-9).astype(int); k = (i >= 0) & (i < w) & (j >= 0) & (j < h); M[j[k], i[k]] = 1; M = cv2.morphologyEx(M, cv2.MORPH_CLOSE, np.ones((25, 25))); M = cv2.dilate(M, np.ones((31, 31)))
num = np.zeros((h, w, 3)); den = np.zeros((h, w)); best = np.zeros((h, w)); used = []
def sample(n):
    c = CAM[n]; uv, dep = project(n, P.reshape(-1, 3), True); uv, dep = uv.reshape(h, w, 2), dep.reshape(h, w); ok = (uv[..., 0] > 20) & (uv[..., 1] > 20) & (uv[..., 0] < c['w'] - 20) & (uv[..., 1] < c['h'] - 20)
    if ok[M > 0].mean() < .02: return None
    u2, d2 = project(n, ALL, True); i, j = np.nan_to_num(u2[:, 0] / B, nan=-9).astype(int), np.nan_to_num(u2[:, 1] / B, nan=-9).astype(int); W2, H2 = c['w'] // B, c['h'] // B; k = (i >= 0) & (i < W2) & (j >= 0) & (j < H2); z = np.full((H2, W2), 1e9, np.float32); o = np.argsort(-d2[k]); z[j[k][o], i[k][o]] = d2[k][o]; z = ndi.minimum_filter(z, 5)
    zi = z[np.clip(np.nan_to_num(uv[..., 1] / B, nan=0).astype(int), 0, H2 - 1), np.clip(np.nan_to_num(uv[..., 0] / B, nan=0).astype(int), 0, W2 - 1)]; vis = ok & (dep < zi + .9 + .006 * dep); vis = ndi.binary_erosion(vis, iterations=5)
    a = photo(n); src = a; foc = c['p'][0] / np.median(dep[ok]); foc0 = CAM['0099']['p'][0] / 110 / S; r = foc / foc0; src = cv2.GaussianBlur(a, (0, 0), r / 2.4) if r > 1.6 else a
    im = cv2.remap(src, np.nan_to_num(uv[..., 0], nan=-1).astype(np.float32), np.nan_to_num(uv[..., 1], nan=-1).astype(np.float32), cv2.INTER_CUBIC).astype(np.float32); m = vis & (M == 0)
    gain = np.median(base[m], 0) / np.maximum(np.median(im[m], 0), 1) if m.sum() > 4000 else None
    dv = (P - np.array(c['C'])); dv /= np.linalg.norm(dv, axis=-1, keepdims=True); dq = P - np.array(CAM['0099']['C']); dq /= np.linalg.norm(dq, axis=-1, keepdims=True); ang = (dv * dq).sum(-1)
    return im, vis, gain, min(r, 1.3), ang
for n in ['0098', '0097', '0100', '0101', '0096', '0095', '0094', '0093', '0091', '0090', '0109', '0110', '0112', '0114', '0111', '0165', '0161', '0181', '0172', '0170']:
    s = sample(n)
    if s is None: continue
    im, vis, gain, r, ang = s; late = int(n) > 126; g = gain if gain is not None else used and np.median([x[1] for x in used if not late], 0); im = im * np.clip(g, .6, 1.7)
    wt = vis * r ** 2 * np.clip((ang + .2) / 1.2, .02, 1) ** 4 * (.12 if late else 1); wt = wt * np.clip(ndi.distance_transform_edt(vis) / 60, .02, 1); wt = wt ** 2; num += im * wt[..., None]; den += wt; used.append((n, np.round(g, 2), round(float(vis[M > 0].mean()), 2)))
    print(n, 'gain', np.round(g, 2), 'sees', round(float(vis[M > 0].mean()), 2), 'of the hidden part', round(time.time() - t0), 's', flush=True)
    if time.time() - t0 > 95: break
fill = num / np.maximum(den, 1e-9)[..., None]; got = den > 1e-7; np.savez_compressed('plate_fill.npz', fill=fill.clip(0, 255).astype(np.uint8), got=got, M=M)
out = base.copy(); m = (M > 0) & got; out[m] = fill[m]; out[(M > 0) & ~got] = (255, 0, 200); Image.fromarray(out.clip(0, 255).astype(np.uint8)).save('check/plate2.jpg', quality=88); print('covered', round(float(got[M > 0].mean()), 3))
