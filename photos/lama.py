"""Object removal with the LaMa model. clean(rgb uint8, mask bool, pad, side) works on a window around each marked spot and puts only the marked pixels back."""
import os, numpy as np, cv2, torch
from scipy import ndimage as ndi
torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", 4))); _m = None
def model():
    global _m
    if _m is None: _m = torch.jit.load('big-lama.pt', map_location='cpu').eval()
    return _m
def clean(rgb, mask, pad=1.2, side=768, feather=2.5, grain=True):
    out = rgb.copy(); lab, n = ndi.label(ndi.binary_dilation(mask, iterations=6)); H, W = mask.shape
    for c in range(1, n + 1):
        ys, xs = np.nonzero(lab == c); cy, cx = (ys.min() + ys.max()) / 2, (xs.min() + xs.max()) / 2; r = max(ys.max() - ys.min(), xs.max() - xs.min()) * (.5 + pad); r = max(r, 120); y0, y1, x0, x1 = int(max(0, cy - r)), int(min(H, cy + r)), int(max(0, cx - r)), int(min(W, cx + r)); win = out[y0:y1, x0:x1]; mm = (mask & (lab == c))[y0:y1, x0:x1]; s = min(1, side / max(win.shape[:2])); h, w = [max(8, int(round(v * s / 8)) * 8) for v in win.shape[:2]]
        a = cv2.resize(win, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; m = cv2.resize(mm.astype(np.float32), (w, h), interpolation=cv2.INTER_AREA) > .01
        with torch.no_grad(): o = model()(torch.from_numpy(a).permute(2, 0, 1)[None], torch.from_numpy(m.astype(np.float32))[None, None])[0].permute(1, 2, 0).numpy()
        o = cv2.resize((o * 255).clip(0, 255), (win.shape[1], win.shape[0]), interpolation=cv2.INTER_CUBIC)
        if grain:      # the same fine grain as around it
            ring = ndi.binary_dilation(mm, iterations=25) & ~ndi.binary_dilation(mm, iterations=4); hp = win.astype(np.float32) - cv2.GaussianBlur(win.astype(np.float32), (0, 0), 1.6); g = np.median(np.abs(hp[ring])) * 1.48 if ring.any() else 0; no = np.random.default_rng(c).normal(0, 1, win.shape[:2]).astype(np.float32); no = cv2.GaussianBlur(no, (0, 0), .7); no = no / no.std() * min(g, 5); o = o + no[..., None]
        al = cv2.GaussianBlur(ndi.binary_dilation(mm, iterations=2).astype(np.float32), (0, 0), feather)[..., None]; out[y0:y1, x0:x1] = (win * (1 - al) + o * al).clip(0, 255).astype(np.uint8)
    return out
