"""small helpers on top of survey.py: gridded rectified pictures in WALL FRAME, and cross sections of the cloud"""
import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from survey import *
T = .0314
def wf(x, y): return (x + T * y, y - T * x)
def unwf(X, Y): d = 1 + T * T; return ((X - T * Y) / d, (Y + T * X) / d)
def gridim(im, u0, v0, res, out, step=.5, mirror=False, scale=1, lab=1):
    im = Image.fromarray(im) if not isinstance(im, Image.Image) else im
    if scale != 1: im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS); res = res / scale
    d = ImageDraw.Draw(im, 'RGBA'); w, h = im.size
    for k in np.arange(np.ceil(u0 / step) * step, u0 + w * res, step):
        x = (k - u0) / res; b = abs(k / lab - round(k / lab)) < .01; d.line((x, 0, x, h), fill=(255, 255, 0, 170 if b else 70)); b and d.text((x + 2, 1), f'{-k if mirror else k:.{0 if lab >= 1 else 1}f}', fill='#ff0', font=FONT, stroke_width=2, stroke_fill='#000')
    for k in np.arange(np.ceil(v0 / step) * step, v0 + h * res, step):
        y = h - (k - v0) / res; b = abs(k / lab - round(k / lab)) < .01; d.line((0, y, w, y), fill=(255, 255, 0, 170 if b else 70)); b and d.text((2, y + 1), f'{k:.{0 if lab >= 1 else 1}f}', fill='#ff0', font=FONT, stroke_width=2, stroke_fill='#000')
    im.convert('RGB').save(out, quality=90); print(out, im.size)
def south(names, y, x0, x1, z0, z1, res, out, step=.5, how='median', scale=1, lab=1):
    """straight-on look north at the plane wall-frame y"""
    im = rectify(names, (*wf(x0, y), z0), (1, -T, 0), (0, 0, 1), x1 - x0, z1 - z0, res, how); gridim(im, x0, z0, res, out, step, scale=scale, lab=lab); return im
def west(names, x, y0, y1, z0, z1, res, out, step=.5, how='median', scale=1, lab=1):
    """look east at plane wall-frame x; picture's right = -y. labels are y"""
    im = rectify(names, (*wf(x, y1), z0), (-T, -1, 0), (0, 0, 1), y1 - y0, z1 - z0, res, how); gridim(im, -y1, z0, res, out, step, mirror=True, scale=scale, lab=lab); return im
def east(names, x, y0, y1, z0, z1, res, out, step=.5, how='median', scale=1, lab=1):
    """look west at plane wall-frame x; picture's right = +y"""
    im = rectify(names, (*wf(x, y0), z0), (T, 1, 0), (0, 0, 1), y1 - y0, z1 - z0, res, how); gridim(im, y0, z0, res, out, step, scale=scale, lab=lab); return im
def top(names, z, x0, x1, y0, y1, res, out, step=.5, how='median', scale=1, lab=1, house=False):
    """look down at level z; right = x, up = y (wall frame unless house)"""
    o = (x0, y0) if house else wf(x0, y0); u, v = ((1, 0, 0), (0, 1, 0)) if house else ((1, -T, 0), (T, 1, 0))
    im = rectify(names, (*o, z), u, v, x1 - x0, y1 - y0, res, how); gridim(im, x0, y0, res, out, step, scale=scale, lab=lab); return im
def views(X, photos, half=110, out='check/w/views.jpg', cell=420, cols=4, lines=()):
    """the same 3D point in several photos: crops with a pixel ruler, cross at the predicted place. X = one house-frame point, or a dict photo -> centre"""
    rows = -(-len(photos) // cols); sh = Image.new('RGB', (cols * (cell + 4), rows * (cell * 3 // 4 + 4)))
    for i, n in enumerate(photos):
        c = X[n] if isinstance(X, dict) else project(n, X)[0]; h = half * (CAM[n]['p'][0] / 16176) ** .5 if not isinstance(half, dict) else half[n]
        if np.isnan(c).any(): continue
        a = photo(n); w2, h2 = h, h * .75; x0, y0, x1, y1 = int(c[0] - w2), int(c[1] - h2), int(c[0] + w2), int(c[1] + h2); s = cell / (x1 - x0)
        M = np.float32([[s, 0, -x0 * s], [0, s, -y0 * s]]); im = Image.fromarray(cv2.warpAffine(a, M, (cell, cell * 3 // 4), flags=cv2.INTER_CUBIC if s > 1 else cv2.INTER_AREA)); d = ImageDraw.Draw(im, 'RGBA')
        st = next(v for v in (5, 10, 20, 50, 100, 200, 500) if (x1 - x0) / v < 11)
        for x in range(-(-x0 // st) * st, x1, st): q = (x - x0) * s; d.line((q, 0, q, im.height), fill=(255, 255, 0, 70)); d.text((q + 1, 1), str(x), fill='#ff0', font=FS, stroke_width=1, stroke_fill='#000')
        for y in range(-(-y0 // st) * st, y1, st): q = (y - y0) * s; d.line((0, q, im.width, q), fill=(255, 255, 0, 70)); d.text((1, q + 1), str(y), fill='#ff0', font=FS, stroke_width=1, stroke_fill='#000')
        for p, q_, *col in lines:
            t = np.linspace(0, 1, 9)[:, None]; uv = (project(n, np.asarray(p, float) * (1 - t) + np.asarray(q_, float) * t) - [x0, y0]) * s
            if not np.isnan(uv).any(): d.line([tuple(v) for v in uv], fill=col[0] if col else '#f0f', width=1)
        if not isinstance(X, dict): q = (c - [x0, y0]) * s; d.line((q[0] - 12, q[1], q[0] - 3, q[1]), fill='#f0f'); d.line((q[0] + 3, q[1], q[0] + 12, q[1]), fill='#f0f'); d.line((q[0], q[1] - 12, q[0], q[1] - 3), fill='#f0f'); d.line((q[0], q[1] + 3, q[0], q[1] + 12), fill='#f0f')
        d.text((4, im.height - 20), n, fill='#0ff', font=FONT, stroke_width=2, stroke_fill='#000'); sh.paste(im, (i % cols * (cell + 4), i // cols * (cell * 3 // 4 + 4)))
    sh.save(out, quality=90); print(out, sh.size)
FS = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 10)
def P(lab, o):
    p = point(o); print(f'{lab:28s} house {p[0]}  wall {np.round(unwf(*p[0][:2]), 3)}  err {p[1]}'); return p[0]
def fit(lab, box, n, ax, t=.8, white=None, show_=True):
    """plane of cloud points in a box: coordinate ax (0 = x, 1 = y) as a line along the other level direction"""
    X, C, N = cloud(); L = C.astype(float).mean(1); x0, x1, y0, y1, z0, z1 = box; ok = (X[:, 0] > x0) & (X[:, 0] < x1) & (X[:, 1] > y0) & (X[:, 1] < y1) & (X[:, 2] > z0) & (X[:, 2] < z1) & (N @ np.array(n, float) > t)
    if white: ok &= L > white
    Q = X[ok]; o = 1 - ax
    if len(Q) < 20: print(lab, 'few', len(Q)); return
    A = np.c_[Q[:, o], np.ones(len(Q))]; b = Q[:, ax]; w = np.ones(len(Q), bool)
    for _ in range(12):
        k = np.linalg.lstsq(A[w], b[w], rcond=None)[0]; r = b - A @ k; s = 1.48 * np.median(abs(r[w] - np.median(r[w]))) + 1e-4; w = abs(r) < max(2.5 * s, .01)
    a, c = np.percentile(Q[:, o], [2, 98]); print(f'{lab:28s} n {w.sum()} slope {k[0]:.4f}  {"xy"[ax]} = {k[0]*a+k[1]:.3f} at {a:.2f}, {k[0]*c+k[1]:.3f} at {c:.2f}  sd {r[w].std():.3f}'); return k
def hit(n, xy, p, nrm):
    """where the sight line through pixel xy of photo n meets the plane through p with normal nrm"""
    o, d = ray(n, xy); nrm = np.asarray(nrm, float); t = ((np.asarray(p, float) - o) @ nrm) / (d @ nrm); return (o + t * d).round(3)
def hz(n, xy, z): return hit(n, xy, (0, 0, z), (0, 0, 1))
def hy(n, xy, y0, slope=0.): return hit(n, xy, (0, y0, 0), (-slope, 1, 0))     # plane y = y0 + slope * x
def hx(n, xy, x0, slope=0.): return hit(n, xy, (x0, 0, 0), (1, -slope, 0))     # plane x = x0 + slope * y
def plane(lab, box, n, t=.93, iters=14, quiet=False):
    """best plane through cloud points in a house-frame box whose normals point along n: returns (point, normal)"""
    X, C, N = cloud(); x0, x1, y0, y1, z0, z1 = box; n = np.array(n, float); n /= np.linalg.norm(n); ok = (X[:, 0] > x0) & (X[:, 0] < x1) & (X[:, 1] > y0) & (X[:, 1] < y1) & (X[:, 2] > z0) & (X[:, 2] < z1) & (N @ n > t); Q = X[ok]
    w = np.ones(len(Q), bool)
    for _ in range(iters):
        c = Q[w].mean(0); _, _, v = np.linalg.svd(Q[w] - c, full_matrices=False); m = v[2] * np.sign(v[2] @ n); r = (Q - c) @ m; s = 1.48 * np.median(abs(r[w])) + 1e-4; w = abs(r) < max(2.5 * s, .012)
    if not quiet: print(f'{lab:22s} n {len(Q)} used {w.sum()}  sd {r[w].std():.3f}  normal {m.round(4)}  z = {-m[0]/m[2]:.4f} x + {-m[1]/m[2]:.4f} y + {(c@m)/m[2]:.3f}')
    return c, m
