"""Measuring tools for the villa, all in the HOUSE FRAME (metres): x = east along the main ridge, y = north to the hill, z = up.
Run with venv/bin/python (has numpy, cv2, PIL, scipy and bpy).
  from survey import *
  project('0161', [[x,y,z], ...])            -> pixels in the original 8064x4536 photo
  show('0161', box=(x0,y0,x1,y1), marks=[...], out='check/a.jpg', width=1400)     crop with a pixel ruler
  draw('0161', lines=[[p0,p1],...], out=...) -> 3D lines (house metres) drawn over the photo
  point({'0161':(px,py), '0100':(px,py)})    -> the 3D point seen at those pixels, and how well the photos agree (pixels)
  rectify(['0161','0162'], origin, u, v, w, h, res)  -> straight-on picture of a flat surface, sampled from the photos (RGB array)
  cloud()                                     -> X (n,3), colours (n,3) uint8, normals (n,3): 1 million surveyed points
  plan(box, zrange, out) / side(axis, looking, slab, box, out)   -> measured drawings with a 1 m grid
"""
import json, glob, os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS = None
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'; ROOT = HERE + 'photos/'      # photos/helicam and photos/edited hold the originals
CAM = json.load(open(HERE + 'cameras.json')); FONT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 14); _img = {}
def path(n): return (glob.glob(f'{HERE}clean/{n}.png') or glob.glob(f'{ROOT}helicam/*_{n}_D.JPG') or glob.glob(f'{ROOT}edited/*{n}*.jpg') or glob.glob(f'{ROOT}raw/*{n}*.JPG'))[0]
def photo(n):
    if n not in _img:
        if len(_img) > 5: _img.pop(next(iter(_img)))
        _img[n] = cv2.cvtColor(cv2.imread(path(n)), cv2.COLOR_BGR2RGB)
    return _img[n]
def project(n, X, depth=False):
    c = CAM[n]; X = np.atleast_2d(np.asarray(X, float)); p = (X - c['C']) @ np.array(c['R']).T; f, cx, cy, k1, k2 = c['p']
    with np.errstate(all='ignore'): u = p[:, :2] / p[:, 2:3]
    r = (u ** 2).sum(1, keepdims=True); uv = u * (1 + k1 * r + k2 * r * r) * f + [cx, cy]; uv[(p[:, 2] <= .3) | (r[:, 0] > .6)] = np.nan
    return (uv, p[:, 2]) if depth else uv
def ray(n, xy):
    c = CAM[n]; f, cx, cy, k1, k2 = c['p']; d = (np.asarray(xy, float) - [cx, cy]) / f; u = d.copy()
    for _ in range(14): q = (u ** 2).sum(); u = d / (1 + k1 * q + k2 * q * q)
    v = np.array(c['R']).T @ np.array([u[0], u[1], 1.]); return np.array(c['C']), v / np.linalg.norm(v)
def point(obs):
    A = np.zeros((3, 3)); b = np.zeros(3)
    for n, xy in obs.items(): o, d = ray(n, xy); M = np.eye(3) - np.outer(d, d); A += M; b += M @ o
    X = np.linalg.solve(A, b)
    for _ in range(10):
        J, r = [], []
        for n, xy in obs.items(): p0 = project(n, X)[0]; r.append(np.asarray(xy, float) - p0); J.append(np.stack([(project(n, X + e)[0] - p0) / 1e-3 for e in np.eye(3) * 1e-3], 1))
        X = X + np.linalg.lstsq(np.concatenate(J), np.concatenate(r), rcond=None)[0]
    return X.round(3), {n: round(float(np.hypot(*(np.asarray(xy, float) - project(n, X)[0]))), 1) for n, xy in obs.items()}
def _save(im, out, quality=88): (im if isinstance(im, Image.Image) else Image.fromarray(im)).save(out, quality=quality); print(out, (im.size if isinstance(im, Image.Image) else im.shape[1::-1]))
def show(n, box=None, marks=(), out='check/show.jpg', width=1400, step=None, lines=()):
    a = photo(n); H, W = a.shape[:2]; x0, y0, x1, y1 = [int(v) for v in (box or (0, 0, W, H))]; x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1); s = width / (x1 - x0)
    im = Image.fromarray(cv2.resize(a[y0:y1, x0:x1], (width, round((y1 - y0) * s)), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)); d = ImageDraw.Draw(im, 'RGBA')
    step = step or next(v for v in (10, 20, 50, 100, 200, 500, 1000) if (x1 - x0) / v < 17)
    for x in range(-(-x0 // step) * step, x1, step): X = (x - x0) * s; d.line((X, 0, X, im.height), fill=(255, 255, 0, 90)); d.text((X + 2, 1), str(x), fill='#ff0', font=FONT, stroke_width=2, stroke_fill='#000')
    for y in range(-(-y0 // step) * step, y1, step): Y = (y - y0) * s; d.line((0, Y, im.width, Y), fill=(255, 255, 0, 90)); d.text((2, Y + 1), str(y), fill='#ff0', font=FONT, stroke_width=2, stroke_fill='#000')
    for p, q, *col in lines:
        t = np.linspace(0, 1, 9)[:, None]; uv = (project(n, np.asarray(p, float) * (1 - t) + np.asarray(q, float) * t) - [x0, y0]) * s
        if not np.isnan(uv).any(): d.line([tuple(v) for v in uv], fill=col[0] if col else '#f0f', width=2)
    for m in marks:
        lab, X = m; u = (project(n, X)[0] - [x0, y0]) * s
        if not np.isnan(u).any(): d.ellipse((u[0] - 5, u[1] - 5, u[0] + 5, u[1] + 5), outline='#f0f', width=2); d.text((u[0] + 7, u[1] + 3), str(lab), fill='#f0f', font=FONT, stroke_width=2, stroke_fill='#000')
    _save(im, out)
def draw(n, lines, out='check/draw.jpg', width=1900, box=None): show(n, box, (), out, width, 1000, lines)
def rectify(names, origin, u, v, w, h, res=.005, how='median', view=None):
    """origin = one corner (house metres), u and v = directions of the picture's width (right) and HEIGHT (up). how: 'median' of all photos, or 'first' that sees it"""
    u, v = np.asarray(u, float), np.asarray(v, float); u /= np.linalg.norm(u); v /= np.linalg.norm(v); nx, ny = int(round(w / res)), int(round(h / res)); out = []
    gx, gy = np.meshgrid((np.arange(nx) + .5) * res, h - (np.arange(ny) + .5) * res); P = np.asarray(origin, float) + gx[..., None] * u + gy[..., None] * v
    for n in names:
        uv = project(n, P.reshape(-1, 3)).reshape(ny, nx, 2).astype(np.float32); a = photo(n); ok = (uv[..., 0] > 2) & (uv[..., 1] > 2) & (uv[..., 0] < a.shape[1] - 3) & (uv[..., 1] < a.shape[0] - 3)
        mm = np.linalg.norm(uv[ny // 2, min(nx - 1, nx // 2 + 1)] - uv[ny // 2, nx // 2]); src = a if not mm > 1.7 else cv2.GaussianBlur(a, (0, 0), mm / 2.4)
        r = cv2.remap(src, np.nan_to_num(uv[..., 0], nan=-1), np.nan_to_num(uv[..., 1], nan=-1), cv2.INTER_CUBIC, borderValue=0).astype(np.float32); r[~ok] = np.nan; out.append(r)
        if how == 'first' and len(out) > 1: out = [np.where(np.isnan(out[0]), out[1], out[0])]
    with np.errstate(all='ignore'): r = out[0] if len(out) == 1 else np.nanmedian(np.stack(out), 0)
    return np.nan_to_num(r).clip(0, 255).astype(np.uint8)
_c = None
def cloud():
    global _c
    if _c is None: d = np.load(HERE + 'cloud.npz'); _c = d['X'].astype(float), d['C'], d['N'].astype(float)
    return _c
def _raster(U, V, D, C, box, res):
    u0, u1, v0, v1 = box; w, h = int(round((u1 - u0) / res)), int(round((v1 - v0) / res)); i = ((U - u0) / res).astype(int); j = ((v1 - V) / res).astype(int); ok = (i >= 0) & (i < w) & (j >= 0) & (j < h); i, j, D, C = i[ok], j[ok], D[ok], C[ok]; o = np.argsort(D); im = np.zeros((h, w, 3), np.uint8); im[j[o], i[o]] = C[o]
    for _ in range(2):
        e = im.sum(2) == 0
        for s, a in ((1, 0), (-1, 0), (1, 1), (-1, 1)): r = np.roll(im, s, a); m = e & (r.sum(2) > 0); im[m] = r[m]; e &= ~m
    im = Image.fromarray(im); d = ImageDraw.Draw(im, 'RGBA')
    for k in range(int(np.ceil(u0)), int(u1) + 1): x = (k - u0) / res; d.line((x, 0, x, h), fill=(255, 255, 0, 150 if k % 5 == 0 else 55)); k % 5 == 0 and d.text((x + 2, 1), str(k), fill='#ff0', font=FONT, stroke_width=2, stroke_fill='#000')
    for k in range(int(np.ceil(v0)), int(v1) + 1): y = (v1 - k) / res; d.line((0, y, w, y), fill=(255, 255, 0, 150 if k % 5 == 0 else 55)); k % 5 == 0 and d.text((2, y + 1), str(k), fill='#ff0', font=FONT, stroke_width=2, stroke_fill='#000')
    return im
def plan(box=(-48, 32, -28, 30), zrange=(-20, 30), out='check/plan.jpg', res=.05):
    X, C, _ = cloud(); ok = (X[:, 2] > zrange[0]) & (X[:, 2] < zrange[1]); _save(_raster(X[ok, 0], X[ok, 1], X[ok, 2], C[ok], box, res), out)
def side(looking, slab, box, out='check/side.jpg', res=.02):
    """looking: 'north' (from the south side), 'south', 'west' (from the east side) or 'east'. slab = range of y (or x) kept. For 'south' and 'east' the horizontal ruler is mirrored (shows -x or -y... values printed are of -x for south, -y for east)"""
    X, C, _ = cloud(); ax = 1 if looking in ('north', 'south') else 0; s = {'north': -1, 'south': 1, 'west': 1, 'east': -1}[looking]; dep = X[:, ax]; ok = (dep > slab[0]) & (dep < slab[1]); u = X[:, 1 - ax] * (1 if looking in ('north', 'west') else -1)
    _save(_raster(u[ok], X[ok, 2], s * dep[ok], C[ok], box, res), out)
