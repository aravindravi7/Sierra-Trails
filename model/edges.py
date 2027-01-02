"""Cut real pieces out of photo 0099. The model says roughly where a piece ends; the photo itself decides the exact edge."""
import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from survey import *
from scipy import ndimage as ndi
from pymatting import estimate_alpha_cf, estimate_foreground_ml
CROP = (3900, 0, 7700, 3000); S = 2; W, H = (CROP[2] - CROP[0]) // S, (CROP[3] - CROP[1]) // S
def flat():
    """the photo over the crop at half size, with the slight bend of the lens taken out, as the 3D camera sees it"""
    f, cx, cy, k1, k2 = CAM['0099']['p']; gx, gy = np.meshgrid(CROP[0] + (np.arange(W) + .5) * S, CROP[1] + (np.arange(H) + .5) * S); u, v = (gx - cx) / f, (gy - cy) / f; r = u * u + v * v; q = 1 + k1 * r + k2 * r * r; a = cv2.GaussianBlur(photo('0099'), (0, 0), .8)
    return cv2.remap(a, (u * q * f + cx - .5).astype(np.float32), (v * q * f + cy - .5).astype(np.float32), cv2.INTER_CUBIC)
def snap(mask, img, band=6, tile=480, veto=None):
    """soft edge for a rough mask, found in the photo inside a narrow band. veto = pixels that can't belong to it"""
    sure, out = ndi.binary_erosion(mask, iterations=band), ~ndi.binary_dilation(mask, iterations=band)
    if veto is not None: sure &= ~veto
    tri = np.full(mask.shape, .5); tri[sure] = 1; tri[out] = 0; al = tri.copy(); ys, xs = np.nonzero(tri == .5)
    for y0 in range(0, mask.shape[0], tile):
        for x0 in range(0, mask.shape[1], tile):
            sl = (slice(max(0, y0 - 24), y0 + tile + 24), slice(max(0, x0 - 24), x0 + tile + 24)); t = tri[sl]
            if not (t[24 if y0 else 0:24 + tile, 24 if x0 else 0:24 + tile] == .5).any(): continue
            if not (t == 1).any() or not (t == 0).any(): continue
            a = estimate_alpha_cf(img[sl].astype(np.float64) / 255, t); c = (slice(y0, min(mask.shape[0], y0 + tile)), slice(x0, min(mask.shape[1], x0 + tile))); al[c] = a[c[0].start - sl[0].start:c[0].stop - sl[0].start, c[1].start - sl[1].start:c[1].stop - sl[1].start]
    al[tri == 1] = 1; al[tri == 0] = 0; return np.clip((al - .08) / .84, 0, 1)
def clean(img, alpha):
    """colours of the piece without what shines through at its edges"""
    return (estimate_foreground_ml(img.astype(np.float64) / 255, alpha.astype(np.float64)) * 255).clip(0, 255)
def splat(P, r=1):
    uv = (project_flat(P) - [CROP[0], CROP[1]]) / S; i, j = np.nan_to_num(uv[:, 0], nan=-9).astype(int), np.nan_to_num(uv[:, 1], nan=-9).astype(int); m = np.zeros((H, W), np.uint8); k = (i >= 0) & (i < W) & (j >= 0) & (j < H); m[j[k], i[k]] = 1; return m
def project_flat(X):
    c = CAM['0099']; p = (np.atleast_2d(np.asarray(X, float)) - c['C']) @ np.array(c['R']).T; f, cx, cy, *_ = c['p']; return p[:, :2] / p[:, 2:3] * f + [cx, cy]
