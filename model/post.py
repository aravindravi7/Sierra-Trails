"""post.py - develops the linear render: clean colours, tinted soft shadow in the alpha, glow at night."""
import os

import numpy as np
import OpenEXR
from PIL import Image, ImageFilter


def lin(h):
    c = np.array([int(h.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)]) / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def srgb(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - 0.055)


def neutral(c, start=0.80, desat=0.12):
    """Khronos-style neutral curve: base colours stay true, only highlights roll off."""
    x = c.min(-1, keepdims=True)
    off = np.where(x < 0.08, x - 6.25 * x * x, 0.04)
    c = c - off * 0.22
    p = np.maximum(c.max(-1, keepdims=True), 1e-6)
    d = 1 - start
    q = 1 - d * d / (p + d - start)
    s = np.where(p < start, 1.0, q / p)
    c2 = c * s
    g = 1 - 1 / (desat * np.maximum(p - q, 0) + 1)
    return np.where(p < start, c2, c2 * (1 - g) + q * g)


def read(exr):
    """Colour, alpha and the 'solid' mask (1 on the toy, 0 on the shadow floor) from the multi-part EXR."""
    f = OpenEXR.File(exr, separate_channels=True)
    ch = {n: c.pixels for q in f.parts for n, c in q.channels.items()}
    get = lambda end: next((np.asarray(v, np.float32) for n, v in ch.items() if n.endswith(end)), None)
    rgb = np.stack([get('Combined.R'), get('Combined.G'), get('Combined.B')], -1)
    solid = get('solid.X')
    assert solid is not None, 'render without the solid pass'
    return rgb, np.clip(get('Combined.A'), 0, 1), np.clip(solid, 0, 1)


def blur(a, r):
    """Gaussian blur of a float image through a few box passes."""
    r = max(1, int(r))
    out = a.astype(np.float32)
    for ax in (0, 1):
        for _ in range(3):
            pad = [(0, 0)] * out.ndim; pad[ax] = (r + 1, r)
            c = np.cumsum(np.pad(out, pad, mode='constant'), axis=ax, dtype=np.float64)
            sl = lambda a, b: tuple(slice(a, b) if i == ax else slice(None) for i in range(out.ndim))
            n = 2 * r + 1
            out = ((c[sl(n, None)] - c[sl(None, -n)]) / n).astype(np.float32)
    return out


def spread_shadow(sh, ob, w):
    """Shadow density as a smooth field that runs on underneath the toy, so edges carry no halo."""
    r = max(2, round(w / 400))
    near = blur((ob > 0.004).astype(np.float32), r) > 1e-4         # everything touching the toy is unknown
    k = (~near).astype(np.float32)
    s1 = blur(sh * k, r) / np.maximum(blur(k, r), 1e-4)
    s2 = blur(sh * k, 4 * r) / np.maximum(blur(k, 4 * r), 1e-4)
    return np.where(blur(k, r) > 0.05, s1, s2)


def calm_glass(al, rgb, solid):
    """The denoiser leaves alpha alone: smooth it inside panes that look through to the page."""
    part = (al > 0.02) & (al < 0.975) & (solid > 0.5)
    n = part.astype(np.float32)
    for ax in (0, 1):                                # erode by two pixels so edges stay crisp
        for _ in range(2):
            n = np.minimum(n, np.minimum(np.roll(n, 1, ax), np.roll(n, -1, ax)))
    if n.sum() < 10:
        return al, rgb
    w = part.astype(np.float32)
    a = al * w
    k = blur(w, 2)
    s = blur(a, 2) / np.maximum(k, 1e-3)
    out = np.where(n > 0, s, al)
    r = rgb / np.maximum(al, 1e-3)[..., None]
    rs = blur(rgb * w[..., None], 1) / np.maximum(blur(al * w, 1), 1e-3)[..., None]
    rgb = np.where((n > 0)[..., None], rs * out[..., None], rgb)
    return out, rgb


def develop(exr, png, night=False, exposure=1.0, sat=1.0, shadow='#5a2a00', shadow_gain=0.9, glow=None, keep=False, mask=None, edge=0.09, film=0.0):
    rgb, al, solid = read(exr) if isinstance(exr, str) else exr
    h, w = al.shape
    rgb = np.nan_to_num(rgb) * exposure
    al, rgb = calm_glass(al, rgb, solid)
    sh = np.clip(al - solid, 0, 1)                   # shadow only
    ob = np.clip(al - sh, 0, 1)
    sh = spread_shadow(sh, ob, w)
    col = rgb / np.maximum(ob, 1e-4)[..., None]
    halo = None
    if glow:
        k = np.maximum(rgb - 1.0, 0)
        k = k / (1 + k.max(-1, keepdims=True) * 0.25)
        halo = sum(g * blur(k, r * w / 1800) for g, r in glow)
        col = col + halo
    col = np.maximum(col, 0)
    n = neutral(col)
    if film:                                         # lamplight rolls off towards gold, as on film
        k = 0.72
        f = np.where(col < k, col, k + (1 - k) * (1 - np.exp(-(col - k) / (1 - k) * 0.75)))
        n = n * (1 - film) + np.clip(f, 0, 1) * film
    col = n
    lum = (col @ np.array((0.2126, 0.7152, 0.0722)))[..., None]
    col = np.clip(lum + (col - lum) * sat, 0, 1)
    # shadow: smooth, tinted, and gone before the frame ends
    sh = np.clip((sh - 0.045) / 0.955, 0, 1)         # drop the faint far haze, strengthen the contact
    sh = 1 - (1 - sh) ** (2.2 * shadow_gain)
    yy, xx = np.mgrid[0:h, 0:w]
    m = np.minimum(np.minimum(xx, w - 1 - xx) / w, np.minimum(yy, h - 1 - yy) / h)
    m = np.clip((m - 0.015) / (edge - 0.015), 0, 1)  # shadow and glow are gone 1.5% before the frame ends
    m = m * m * (3 - 2 * m)
    sh = sh * m * (1.0 if mask is None else mask)
    sc = srgb(lin('#0b0730' if night else shadow))
    A = np.clip(ob + sh * (1 - ob), 0, 1)
    C = srgb(col)
    out = (C * ob[..., None] + sc * (A - ob)[..., None]) / np.maximum(A, 1e-4)[..., None]
    if halo is not None:                             # let lamps glow a little past the silhouette
        hv = srgb(np.clip(halo, 0, 1)); ha = np.clip(hv.max(-1) - 0.03, 0, 1) * (1 - A) * 0.9 * m
        A2 = A + ha
        out = (out * A[..., None] + hv / np.maximum(hv.max(-1, keepdims=True), 1e-4) * ha[..., None]) / np.maximum(A2, 1e-4)[..., None]
        A = A2
    rng = np.random.default_rng(0)
    im = np.concatenate([out, A[..., None]], -1) * 255 + rng.uniform(-0.5, 0.5, (h, w, 1)) * (A[..., None] > 0.002)
    im = np.clip(np.round(im), 0, 255).astype(np.uint8)
    im[A < 0.002] = 0
    im[:2] = im[-2:] = 0; im[:, :2] = im[:, -2:] = 0
    Image.fromarray(im, 'RGBA').save(png + '.part', format='PNG', compress_level=6)
    os.replace(png + '.part', png)                   # never a half-written picture


def over(png, hexc, size=None):
    """Composite a finished picture on a page colour."""
    im = Image.open(png).convert('RGBA')
    if size:
        im = im.resize(size if isinstance(size, tuple) else (size, round(size * im.height / im.width)), Image.LANCZOS)
    bg = Image.new('RGBA', im.size, hexc)
    return Image.alpha_composite(bg, im).convert('RGB')
