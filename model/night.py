"""The daytime drone view at night, lit by the real lights: the light in night photo 0018 is carried over through the surveyed shape of the place. -> night.webp (2688 x 1512)"""
import sys, time; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from survey import *; from scipy import ndimage as ndi
t0 = time.time(); CAM['n'] = json.load(open('camera_night.json')); W, H, s = 2688, 1512, 3; X, C, N = cloud(); c = CAM['0099']; f, cx, cy, k1, k2 = c['p']
def zbuf(n, P, w, h, k, r=1):
    uv, d = project(n, P, True); i, j = np.nan_to_num(uv[:, 0] / k, nan=-9).astype(int), np.nan_to_num(uv[:, 1] / k, nan=-9).astype(int); z = np.full((h, w), 1e9, np.float32)
    for dx in range(-r, r + 1):
        for dy in range(-r, r + 1): a, b = i + dx, j + dy; m = (a >= 0) & (a < w) & (b >= 0) & (b < h); np.minimum.at(z, (b[m], a[m]), d[m])
    return z
# distance to what photo 0099 shows, at a third of its size
z = zbuf('0099', X, W, H, s, 2); have = z < 1e8; z = np.where(have, z, np.nan)
gx, gy = np.meshgrid((np.arange(W) + .5) * s, (np.arange(H) + .5) * s); u, v = (gx - cx) / f, (gy - cy) / f
for _ in range(6): q = u * u + v * v; g = 1 + k1 * q + k2 * q * q; u, v = (gx - cx) / f / g, (gy - cy) / f / g
ray = np.stack([u, v, np.ones_like(u)], -1); O = np.array(c['C']); R = np.array(c['R'])
try:   # the house itself from the model (distance along the ray -> depth)
    D = np.load('work/rays-full.npz')['D']; D = D / np.linalg.norm(np.stack(list(np.meshgrid((3900 + (np.arange(1900) + .5) * 2 - cx) / f, ((np.arange(1500) + .5) * 2 - cy) / f)) + [np.ones((1500, 1900))], -1), axis=-1); d = cv2.resize(np.nan_to_num(D, nan=0), (1267, 1000), interpolation=cv2.INTER_NEAREST); tree = np.zeros((1000, 1267), bool); t = np.load('trees.npz')['al']; tree = cv2.resize(t, (1267, 1000), interpolation=cv2.INTER_AREA) > .5; m = (d > 1) & ~tree; z[0:1000, 1300:2567][m] = d[m]; print('house in')
except FileNotFoundError: print('no model yet')
pool = np.zeros((H, W), np.uint8); P = [(-16.44, 1.13), (-16.3, -3.28), (-24.8, -3.48), (-24.75, -1.18), (-22.12, -1.18), (-22.16, .97)]; uv = project('0099', [(*p, 1.75) for p in P]) / s; cv2.fillPoly(pool, [np.round(uv).astype(np.int32)], 1)
leaf = cv2.cvtColor(cv2.resize(photo('0099'), (W, H), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2HSV); green = (leaf[..., 0] > 26) & (leaf[..., 0] < 80) & (leaf[..., 1] > 60); flat = (1.75 - O[2]) / (ray @ R)[..., 2]; w_ = (pool > 0) & ~ndi.binary_opening(green, iterations=2); z[w_] = flat[w_]
idx = ndi.distance_transform_edt(np.isnan(z), return_distances=False, return_indices=True); z = z[tuple(idx)]; z = ndi.median_filter(z, 3); print('depth', round(time.time() - t0), 's')
Q = (ray * z[..., None]) @ R + O; uv, dn = project('n', Q.reshape(-1, 3), True); uv, dn = uv.reshape(H, W, 2).astype(np.float32), dn.reshape(H, W)
zn = zbuf('n', np.concatenate([X, Q[::2, ::2].reshape(-1, 3)]), 1008, 567, 8, 1); zi = zn[np.clip(np.nan_to_num(uv[..., 1] / 8).astype(int), 0, 566), np.clip(np.nan_to_num(uv[..., 0] / 8).astype(int), 0, 1007)]; vis = (dn < zi + .5 + .012 * dn) & ~np.isnan(uv[..., 0]); vis = cv2.GaussianBlur(ndi.binary_opening(vis, iterations=1).astype(np.float32), (0, 0), 2)
a = photo('0018'); a = cv2.fastNlMeansDenoisingColored(cv2.resize(a, (4032, 2268), interpolation=cv2.INTER_AREA), None, 5, 9, 5, 15) if '--fast' not in sys.argv else cv2.resize(a, (4032, 2268), interpolation=cv2.INTER_AREA); a = a.astype(np.float32); dark = np.median(a[1500:, 3000:].reshape(-1, 3), 0); print('dark level', dark, round(time.time() - t0), 's'); a = np.clip(a - dark * 1.15, 0, None)
uv = np.nan_to_num(uv, nan=-9); L = cv2.remap(a, uv[..., 0] / 2, uv[..., 1] / 2, cv2.INTER_LINEAR, borderValue=0) * vis[..., None]; np.savez_compressed('work/nightlight.npz', L=L.clip(0, 255).astype(np.uint8), z=z.astype(np.float32))
# the day photo under a dark blue sky, plus the real light
day = cv2.resize(photo('0099'), (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; lin = day ** 2.2; g = lin @ [.3, .59, .11]; moon = (lin * .55 + g[..., None] * .45) * np.array([.030, .046, .085]); light = (L / 255) ** 2.0; glow = sum(k * cv2.GaussianBlur(light, (0, 0), sg) for k, sg in ((.16, 5), (.12, 18), (.10, 60))); warm = glow * (.25 + 2.2 * lin); out = moon + light * 1.25 + warm * 1.4; out = (1 - np.exp(-out * 1.5)) / (1 - np.exp(-1.5)); out = out.clip(0, 1) ** (1 / 2.2)
Image.fromarray((out * 255).astype(np.uint8)).save('night.webp'); Image.fromarray((out * 255).astype(np.uint8)).resize((1900, 1069)).save('check/night.jpg', quality=88); print(round(time.time() - t0), 's')
