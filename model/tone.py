"""The colours of the website's pictures. Works in OKLab, so brightness, warmth and colour strength can be changed one at a time.
The Weekend Kit's drone photo was taken under a hard midday sun. KIT calms it: a grey roof instead of a blue one, olive greens, a little warmth."""
import numpy as np
KIT = dict(chroma=.82, warm=.3, lift=.03, hue=[(285, 45, 0, .45), (135, 42, -10, .82), (50, 30, 4, .92)])
A = np.array([[.4122214708, .5363325363, .0514459929], [.2119034982, .6806995451, .1073969566], [.0883024619, .2817188376, .6299787005]]); B = np.array([[.2104542553, .7936177850, -.0040720468], [1.9779984951, -2.4285922050, .4505937099], [.0259040371, .7827717662, -.8086757660]]); A_, B_ = np.linalg.inv(A), np.linalg.inv(B)
def tone(rgb, chroma=1., warm=0., lift=0., hue=()):
    """rgb: array with values 0 to 255. hue: (which colour in degrees, how wide, turned by, strength)"""
    c = np.asarray(rgb, np.float32) / 255; l = np.where(c <= .04045, c / 12.92, (np.maximum(c, 0) + .055) ** 2.4 / 1.055 ** 2.4); lab = np.cbrt(l @ A.T) @ B.T; L, a, b = lab[..., 0], lab[..., 1], lab[..., 2]
    L = np.where(L > .8, .8 + (1 - np.exp(-(L - .8) / .2)) * .2, L); L = L + lift * (1 - L.clip(0, 1)) ** 4; C = np.hypot(a, b); h = np.degrees(np.arctan2(b, a)) % 360
    for mid, wide, turn, strength in hue: k = np.cos(np.minimum(np.abs((h - mid + 180) % 360 - 180) / wide, 1) * np.pi / 2) ** 2; h = h + turn * k; C = C * (1 - (1 - strength) * k)
    C = C * chroma; C = np.where(C > .12, .12 + (C - .12) * .82, C); r = np.radians(h); o = np.stack([L, C * np.cos(r), C * np.sin(r) + warm * .016 * (.35 + L)], -1) @ B_.T; o = np.maximum(o ** 3 @ A_.T, 0); return (np.where(o <= .0031308, o * 12.92, 1.055 * np.maximum(o, 1e-9) ** (1 / 2.4) - .055) * 255).clip(0, 255).astype(np.float32)
