"""The leaves that stand in front of the house, as a layer of their own."""
from edges import *; import time
t = time.time(); img = flat(); hsv = cv2.cvtColor(img, cv2.COLOR_RGB2HSV).astype(int); h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]; r, g, b = [img[..., i].astype(int) for i in range(3)]
def area(*p): m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.array(p, np.int32)], 1); return m > 0
green = (h > 26) & (h < 88) & (s > 46) & (v > 34) & (g > r * .98) & (g > b * 1.08); leaf = ndi.gaussian_filter(green.astype(np.float32), 3)
where = area((180, 1170), (420, 1150), (560, 1190), (700, 1290), (700, 1390), (760, 1500), (100, 1500)) | area((880, 1290), (960, 1215), (1180, 1230), (1290, 1180), (1340, 1040), (1500, 960), (1560, 900), (1540, 700), (1640, 690), (1900, 900), (1900, 1500), (880, 1500))
sure = where & (leaf > .62); sure = ndi.binary_opening(sure, iterations=1); none = ~where | (leaf < .10); tri = np.full((H, W), .5); tri[sure] = 1; tri[none] = 0
al = np.zeros((H, W)); T = 380
for y0 in range(1100 - 420, H, T):
    for x0 in range(0, W, T):
        sl = (slice(max(0, y0 - 30), min(H, y0 + T + 30)), slice(max(0, x0 - 30), min(W, x0 + T + 30))); q = tri[sl]
        if not (q > 0).any(): continue
        a = estimate_alpha_cf(img[sl].astype(np.float64) / 255, q) if (q == .5).any() and (q == 1).any() and (q == 0).any() else q; c = (slice(y0, min(H, y0 + T)), slice(x0, min(W, x0 + T))); al[c] = a[c[0].start - sl[0].start:c[0].stop - sl[0].start, c[1].start - sl[1].start:c[1].stop - sl[1].start]
al = np.clip((al - .1) / .8, 0, 1); al[~where] = 0; fg = clean(img, al); np.savez_compressed('trees.npz', al=al.astype(np.float32), fg=fg.astype(np.uint8)); bg = np.array([236, 60, 140.]); o = fg * al[..., None] + bg * (1 - al[..., None]); Image.fromarray(o.astype(np.uint8)).crop((60, 640, 1900, 1500)).save('check/trees.jpg', quality=88); print(round(time.time() - t), 's')
