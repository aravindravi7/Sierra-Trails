"""The hillside behind the house, from the other photos of the same flight. Writes plate_fill.npz (colour, weight) at 1/2 photo size for the crop."""
import sys, time; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from survey import *
from scipy import ndimage as ndi
t0 = time.time(); X, C, N = cloud(); x, y, z = X.T
HOUSE = (x > -9.6) & (x < 9.4) & (y > -7.2) & (y < 6.9) & (z > -5.4) | (x > -3.8) & (x < 7.6) & (y > 0) & (y < 12.2) & (z > -1.0) | (x > -13) & (x < -7) & (y > .2) & (y < 2.8) & (z > -1.0)
# ground heights on a 25 cm grid: the low points of each cell, holes filled smoothly
G = .25; x0, y0, nx, ny = -60, -40, 480, 640; i, j = ((x - x0) / G).astype(int), ((y - y0) / G).astype(int); ok = ~HOUSE & (i >= 0) & (i < nx) & (j >= 0) & (j < ny) & (z > -14) & (z < 70)
o = np.argsort(-z[ok]); H = np.full((ny, nx), np.nan); cnt = np.zeros((ny, nx)); H[j[ok][o], i[ok][o]] = z[ok][o]; np.add.at(cnt, (j[ok], i[ok]), 1)
low = ndi.generic_filter(H, lambda v: np.nanpercentile(v, 30) if np.isfinite(v).sum() > 3 else np.nan, size=5) if False else H
have = np.isfinite(low); yy, xx = np.mgrid[0:ny, 0:nx]; wy, wx = y0 + (yy + .5) * G, x0 + (xx + .5) * G
# fixed levels where the survey cannot see
def put(a, b, c, d, lev): m = (wx > a) & (wx < b) & (wy > c) & (wy < d); low[m] = lev; have[m] = True
put(-8, 7.6, 4.8, 8.6, -1.43); put(7.6, 10.1, 5.4, 9.3, -2.13); put(-7.4, 7.4, -4.2, 4.8, -4.6)
idx = ndi.distance_transform_edt(~have, return_distances=False, return_indices=True); F = low[tuple(idx)]; K = have.astype(float)
for s in (24, 12, 6, 3): n = ndi.gaussian_filter(K, s) + 1e-4; g = ndi.gaussian_filter(np.where(have, low, 0) * K, s) / n; F = np.where(have, F, g if s == 24 else np.where(ndi.gaussian_filter(K, s) > .04, g, F))
F = np.where(have, F, ndi.gaussian_filter(F, 2)); F = ndi.median_filter(F, 3); np.savez('ground.npz', F=F, x0=x0, y0=y0, G=G, have=have); print('ground', round(time.time() - t0), 's')
def ground(px, py): return ndi.map_coordinates(F, [(py - y0) / G - .5, (px - x0) / G - .5], order=1, mode='nearest')
# rays of photo 0099 over the crop, at half size
CROP = (3900, 0, 7700, 3000); S = 2; w, h = (CROP[2] - CROP[0]) // S, (CROP[3] - CROP[1]) // S; c = CAM['0099']; f, cx, cy, k1, k2 = c['p']
u, v = np.meshgrid((CROP[0] + (np.arange(w) + .5) * S - cx) / f, (CROP[1] + (np.arange(h) + .5) * S - cy) / f); q = u * u + v * v; d = np.stack([u, v, np.ones_like(u)], -1) @ np.array(c['R']); d /= np.linalg.norm(d, axis=-1, keepdims=True); O = np.array(c['C'])
t = np.full((h, w), np.nan); alive = np.ones((h, w), bool); prev = np.full((h, w), 60.)
for s in np.arange(60, 330, .4):
    p = O + d[alive] * s; hit = p[:, 2] < ground(p[:, 0], p[:, 1]); a = np.argwhere(alive)[hit]; t[a[:, 0], a[:, 1]] = s; alive[a[:, 0], a[:, 1]] = False
    if not alive.any(): break
lo, hi = t - .4, t.copy()
for _ in range(8): m = (lo + hi) / 2; p = O + d * np.nan_to_num(m, nan=200)[..., None]; b = p[..., 2] < ground(p[..., 0], p[..., 1]); hi = np.where(b, m, hi); lo = np.where(b, lo, m)
P = O + d * np.nan_to_num(hi, nan=250)[..., None]; miss = np.isnan(t); print('rays', round(time.time() - t0), 's, no ground', round(float(miss.mean()), 3))
np.savez_compressed('plate_pos.npz', P=P.astype(np.float32), miss=miss)
