"""makes the textures for shell.py and parts.py from the drone photos (run once: python shell_tex.py). Everything lands in tex/."""
from mytools import *; import roofgeo as G
from scipy.ndimage import median_filter, gaussian_filter
SLATE = 'slate'; R = .006; X0, X1, Y0, Y1 = -9.3, 9.3, -7.0, 12.0; TEX = HERE + 'tex/'
def grid(): nx, ny = round((X1 - X0) / R), round((Y1 - Y0) / R); return np.meshgrid(X0 + (np.arange(nx) + .5) * R, Y1 - (np.arange(ny) + .5) * R)
def ortho(n, x, y, z):
    """colours photo n shows at the roof points, and where it really sees them"""
    sh = x.shape; uv, d = project(n, np.stack([x, y, z], -1).reshape(-1, 3), True); uv = uv.reshape(*sh, 2).astype(np.float32); d = d.reshape(sh); a = photo(n); ok = (z > -50) & (uv[..., 0] > 3) & (uv[..., 1] > 3) & (uv[..., 0] < a.shape[1] - 4) & (uv[..., 1] < a.shape[0] - 4) & ~np.isnan(uv[..., 0])
    q = 5; i, j = np.nan_to_num(uv[..., 1] / q).astype(int), np.nan_to_num(uv[..., 0] / q).astype(int); zb = np.full((a.shape[0] // q + 2, a.shape[1] // q + 2), 1e9); np.minimum.at(zb, (i[ok], j[ok]), d[ok]); zb = cv2.erode(zb, np.ones((3, 3))); ok2 = ok.copy(); ok2[ok] = d[ok] < zb[i[ok], j[ok]] + .22
    c = cv2.remap(a, np.nan_to_num(uv[..., 0], nan=-1), np.nan_to_num(uv[..., 1], nan=-1), cv2.INTER_CUBIC); return c, ok2
def save(im, n): Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).save(TEX + n + '.png'); print('tex', n, im.shape[1::-1])
def flat(im, s):
    """takes slow light changes out"""
    im = im.astype(np.float32); m = im.mean((0, 1)); g = cv2.GaussianBlur(im, (0, 0), s, borderType=cv2.BORDER_REFLECT); return im / np.maximum(g, 4) * m
def wrap(im, fx, fy):
    """edges faded into each other so that the picture repeats"""
    im = im.astype(np.float32)
    if fx: t = np.linspace(0, 1, fx)[None, :, None]; b = im[:, :-fx].copy(); b[:, :fx] = im[:, :fx] * t + im[:, -fx:] * (1 - t); im = b
    if fy: t = np.linspace(0, 1, fy)[:, None, None]; b = im[:-fy].copy(); b[:fy] = im[:fy] * t + im[-fy:] * (1 - t); im = b
    return im
def hidden(x, y, z):
    """roof points that 0099 sees only through a dormer's front or side"""
    C = np.array(CAM['0099']['C']); h = np.zeros(x.shape, bool)
    with np.errstate(all='ignore'):
        for c0, c1 in ((-5.75, -1.05), (.45, 5.15)):
            t = (-5.235 - C[1]) / (y - C[1]); xx, zz = C[0] + (x - C[0]) * t, C[2] + (z - C[2]) * t; h |= (t < .9995) & (xx > c0) & (xx < c1) & (zz > 2.1) & (zz < 7)
            for e in (c0 + .1, c1 - .1): t = (e - C[0]) / (x - C[0]); yy, zz = C[1] + (y - C[1]) * t, C[2] + (z - C[2]) * t; h |= (t < .9995) & (t > 0) & (yy > -5.3) & (yy < -2.6) & (zz > G.zS(e, yy) - .03) & (zz < 4.6)
        # the glass pane between the dormers
        h |= (x > -1.2) & (x < .62) & (y > -5.0) & (y < -3.3) & (z < 4.2)
    return h
def roof():
    x, y = grid(); z, k = G.top(x, y); c, ok = ortho('0099', x, y, z); out = np.zeros(c.shape, np.float32); lin = lambda v: np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4)
    for i, n in enumerate(G.NAMES):
        m = k == i; v = m & ok & (c.sum(2) > 60) & ~hidden(x, y, z); v = cv2.erode(v.astype(np.uint8), np.ones((9, 9))) > 0; cols = c[v].astype(float) if v.sum() > 20000 else np.array([[196, 207, 230.]]); mid = np.median(cols, 0)
        if v.sum() > 20000: dist = np.abs(c.astype(float) - mid).max(2); v &= dist < 75; v = cv2.erode(v.astype(np.uint8), np.ones((3, 3))) > 0
        fill = np.zeros(c.shape, np.float32) + mid; w = v.astype(np.float32)
        q8, h8, w8 = 8, c.shape[0] // 8, c.shape[1] // 8; cs = cv2.resize(c.astype(np.float32) * w[..., None], (w8, h8), interpolation=cv2.INTER_AREA); ws = cv2.resize(w, (w8, h8), interpolation=cv2.INTER_AREA); fl = np.zeros((h8, w8, 3), np.float32) + mid.astype(np.float32)
        for s_ in (16, 6, 2): q = cv2.GaussianBlur(ws, (0, 0), s_); b = cv2.GaussianBlur(cs, (0, 0), s_) / np.maximum(q, 1e-4)[..., None]; t = np.clip(q * 6, 0, 1)[..., None]; fl = fl * (1 - t) + b * t
        fill = cv2.resize(fl, (c.shape[1], c.shape[0]), interpolation=cv2.INTER_LINEAR)
        a = np.where(v[..., None], c, fill).astype(np.float32)
        
        if n in ('N', 'WE', 'AE', 'BE'): out[m] = a[m] * np.random.default_rng(1).normal(1, .012, m.sum())[:, None]; continue
        r, q = np.where(m); r0, r1, q0, q1 = r.min(), r.max() + 1, q.min(), q.max() + 1; s = a[r0:r1, q0:q1]; size = (1, 47, 1) if n in 'SN' else (47, 1, 1); s = median_filter(s[::2, ::2] if 0 else s, size=size); s = cv2.GaussianBlur(s, (0, 0), 1.2); mm = m[r0:r1, q0:q1]; out[r0:r1, q0:q1][mm] = s[mm]
        print(n, 'seen', round(float(v.sum() / max(1, m.sum())), 2), 'median colour', mid.round())
    e = out.sum(2) == 0; out[e] = (196, 207, 230); save(out, 'roof_plan')
def stones():
    sl = -.0156; S = lambda n, y, x0, x1, z0, z1, res: rectify([n], (x0, y + sl * x0, z0), (1, sl, 0), (0, 0, 1), x1 - x0, z1 - z0, res, 'first')
    a = flat(S('0148', -4.30, 2.42, 4.50, -2.10, -1.535, .003), 60); a *= a.mean() / cv2.GaussianBlur(a.mean((1, 2)).reshape(-1, 1), (1, 0) if 0 else (1, 31), 0, sigmaY=7).reshape(-1, 1, 1); a = wrap(a, 22, 0); rows = [np.roll(a if i % 2 == 0 else a[:, ::-1], int(a.shape[1] * f), 1) for i, f in enumerate((0, .37, .71, .19, .55))]; save(np.concatenate(rows), 'cladding'); print('   size m', a.shape[1] * .003, len(rows) * a.shape[0] * .003)
    b = S('0161', -4.27, 3.02, 5.34, -5.52, -4.68, .004); b = cv2.inpaint(b, cv2.dilate((cv2.GaussianBlur(b, (0, 0), 3).mean(2) < 62).astype(np.uint8), np.ones((9, 9))), 9, cv2.INPAINT_TELEA); b = flat(b, 60); b = wrap(b, 40, 25); g = b.mean(2, keepdims=True); b = b * .35 + g * .65 * np.array([1.0, 1.0, 1.02]); b = np.concatenate([b, np.roll(b[:, ::-1], b.shape[1] // 3, 1)]); save(b, 'rubble'); print('   size m', b.shape[1] * .004, b.shape[0] * .004)
def deck():
    d = rectify(['0109'], (-3, -6.7, -4.6), (1, 0, 0), (0, 1, 0), 5, 2.5, .005, 'first').astype(np.float32)[40:234, 330:770]; h, w = d.shape[:2]; g = d.mean(2); med = np.median(g, 1, keepdims=True); bad = (g < med - 38) | ((d[..., 0] - d[..., 2]) < 42); bad = cv2.dilate(bad.astype(np.uint8), np.ones((3, 13))) > 0
    for r in range(h):
        ok = ~bad[r]; idx = np.arange(w)
        if ok.sum() > 20:
            for q in range(3): d[r, :, q] = np.interp(idx, idx[ok], d[r, ok, q])
    rng = np.random.default_rng(3); d += cv2.GaussianBlur(rng.normal(0, 1, d.shape[:2]).astype(np.float32), (0, 0), sigmaX=9, sigmaY=.6)[..., None] * 42; d = wrap(flat(d, 90), 60, 16); h, w = d.shape[:2]
    for r in range(0, h, 22): d[r:r + 1] *= .72                                # the board joints, 11 cm
    save(d, 'deck'); print('   size m', w * .005, h * .005)
def slate():
    """10 x 3 whole tiles of the real paving (0094), laid three times with a shift; the light corners softened so that the repeat does not show"""
    d = rectify(['0094'], (-10, 5.3, -1.43), (1, 0, 0), (0, 1, 0), 7.2, 2.9, .005, 'first')[152:387, 499:1285]; d = flat(d, 60); m = d.mean((0, 1)); k = d - m; k = np.where(k > 0, 15 * np.tanh(k / 22), k * .9); g = (m + k).clip(0, 255); t = 79; g = np.concatenate([g, np.roll(g, 3 * t, 1), np.roll(g, 6 * t, 1)[:, ::-1]]); q = g / 255.; q = np.where(q <= .04045, q / 12.92, ((q + .055) / 1.055) ** 2.4) * (.750, .739, .730); g = np.where(q <= .0031308, q * 12.92, 1.055 * q ** (1 / 2.4) - .055) * 255.      # matched to 0099 with the site rendered alone
    save(g, SLATE); print('   size m', g.shape[1] * .005, g.shape[0] * .005)
    d = rectify(['0100'], (-10.5, .9, -1.43), (1, 0, 0), (0, 1, 0), 3.2, 3.4, .005, 'first')[30:330, 10:430]; save(wrap(flat(d, 50), 60, 60), 'lawn')
def tiles():
    p = rectify(['0180'], (-5.25 + .046 * 1.95, 1.95, 1.9), (-.046, -1, 0), (0, 0, 1), .9, .75, .0015, 'first').astype(np.float32); u = np.zeros((408, 408, 3), np.float32); u[:373] = p[127:500, 59:467]; u[382:408] = p[101:127, 59:467]; u[370:382] = u[366:370].mean(0) * np.linspace(1, 0, 12)[:, None, None] + u[382:386].mean(0) * np.linspace(0, 1, 12)[:, None, None]; g = cv2.GaussianBlur(u, (0, 0), 90, borderType=cv2.BORDER_WRAP if 0 else cv2.BORDER_REFLECT); u = u / g * g.mean((0, 1)); save(u, 'pattern')
    # grey floor tile 60 cm with fine joints, and the wood-look balcony tile (80 x 14 cm boards, sizes and colours read off photo 0180)
    rng = np.random.default_rng(5); n = 4; t = 200; f = np.zeros((n * t, n * t, 3), np.float32)
    for i in range(n):
        for j in range(n): f[i * t:(i + 1) * t, j * t:(j + 1) * t] = np.array([168, 166, 161]) * rng.uniform(.95, 1.04)
    cl = sum(cv2.GaussianBlur(rng.normal(0, 1, (n * t, n * t)).astype(np.float32), (0, 0), s, borderType=cv2.BORDER_REFLECT) * s * a for s, a in ((3, 2.2), (14, 3.5), (40, 4.))); f += cl[..., None]
    for k in range(n): f[k * t:k * t + 1] *= .72; f[:, k * t:k * t + 1] *= .72
    save(f, 'floor')
    px = 400; W, H = int(2.4 * px), int(1.4 * px); b = np.zeros((H, W, 3), np.float32); ph = int(.14 * px); pl = int(.8 * px); grain = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), sigmaX=30, sigmaY=1.1) * 70 + cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), sigmaX=90, sigmaY=5) * 130
    for r in range(10):
        o = int((r * .35 % 1) * pl)
        for c in range(-1, 4):
            a0, a1 = max(0, c * pl + o), min(W, (c + 1) * pl + o)
            if a1 > a0: b[r * ph:(r + 1) * ph, a0:a1] = np.array([112, 80, 66]) * rng.uniform(.84, 1.14)
        for c in range(0, 3): q = (c * pl + o) % W; b[r * ph:(r + 1) * ph, q:q + 2] = (150, 128, 116)
        b[r * ph:r * ph + 2] = (134, 110, 98)
    save(b + grain[..., None], 'balcony')
def boards():
    """red-brown platform boards (seen only dimly, on 06457 and 06458) and a plain cement screed for the tops of closed floors"""
    rng = np.random.default_rng(8); px = 300; W, H = int(2.4 * px), int(1.2 * px); pw = int(.15 * px); b = np.zeros((H, W, 3), np.float32); g = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), sigmaX=40, sigmaY=1.0) * 60 + cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), sigmaX=110, sigmaY=4) * 130
    for r in range(H // pw):
        o = int(rng.uniform(0, W)); k = [np.array([122, 82, 60]) * rng.uniform(.82, 1.15) for _ in range(2)]; x = (np.arange(W) + o) % W; b[r * pw:(r + 1) * pw] = np.where((x < W // 2)[None, :, None], k[0], k[1]); b[r * pw:r * pw + 2] *= .45; b[r * pw:(r + 1) * pw, [(W - o) % W, (W // 2 - o) % W]] *= .5
    save(b + g[..., None], 'platform'); n = 600; im = np.zeros((n, n), np.float32)
    for s_, a in ((2, 2.2), (9, 2.0), (40, 2.0)): q = np.fft.ifft2(np.fft.fft2(rng.normal(0, 1, (n, n))) * np.exp(-2 * (np.pi * s_) ** 2 * (np.fft.fftfreq(n)[:, None] ** 2 + np.fft.fftfreq(n)[None] ** 2))).real; im += q / q.std() * a
    save(np.array([186, 184, 179]) + im[..., None], 'screed')
def brick():
    """planter brick tile, 41.4 x 7.4 cm in half bond, straightened from night photo 06899 (camera in cam_court.json); night light and colour taken out, so the day colour comes from gains.json"""
    CAM['06899'] = json.load(open(HERE + 'cam_court.json'))['99']; b = np.array([.377, 8.076, -.967]); d = np.array([.970, .243, 0]); d /= np.linalg.norm(d); o = b - d * 2.2; o[2] = -.967 - .47
    im = rectify(['06899'], o, d, (0, 0, 1), 2.2, .47, .0015, 'first').astype(np.float32)[3:200, 914:1466]; g = im @ np.array([.3, .59, .11], np.float32); g = g / cv2.GaussianBlur(g, (0, 0), 55, borderType=cv2.BORDER_REFLECT); g = 1 + (g - 1) * .9
    g = g[..., None] * 118.; f = g[:, ::-1]; sheet = np.concatenate([np.concatenate([g, f], 1), np.concatenate([f, g], 1)]); save(np.repeat(sheet, 3, 2), 'brick'); print('   size m', sheet.shape[1] * .0015, sheet.shape[0] * .0015)
if __name__ == '__main__':
    import sys
    for f in (sys.argv[1:] or ('roof', 'stones', 'deck', 'slate', 'tiles', 'boards', 'brick')): globals()[f]()
