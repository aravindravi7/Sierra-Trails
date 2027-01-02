"""make.py work [names]     working copies of the originals, 3000 pixels on the long side (originals/ -> w/)
make.py clean [names]   takes out what should not be in the picture (w/ -> c/)
make.py look [names]    straightens, crops and sets the colours (c/ or w/ -> o/)
make.py web [names]     writes the web sizes to prototypes/media"""
import glob, os, sys, time; os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, '.')
import numpy as np, cv2; from PIL import Image, ImageDraw, ImageOps; from concurrent.futures import ProcessPoolExecutor; from recipes import ORIGINALS, R
OUT = '../prototypes/media/'; t0 = time.time()
M1 = np.array([[.4122214708, .5363325363, .0514459929], [.2119034982, .6806995451, .1073969566], [.0883024619, .2817188376, .6299787005]]); M2 = np.array([[.2104542553, .7936177850, -.0040720468], [1.9779984951, -2.4285922050, .4505937099], [.0259040371, .7827717662, -.8086757660]]); I1, I2 = np.linalg.inv(M1), np.linalg.inv(M2)
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); gam = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
def look(rgb, white=None, glow=.3, ev=0., lift=.02, contrast=0., chroma=1., rust=1., warm=0., hue=(), quiet=0, firm=1., **_):
    """rgb: 0..1. Works in OKLab, so brightness, warmth and colour strength stay apart"""
    H, W = rgb.shape[:2]; l = lin(rgb.astype(np.float32)).astype(np.float32)
    if white:      # a patch that is white in real life becomes a soft warm white
        x0, y0, x1, y1 = [int(v / 100 * s) for v, s in zip(white, (W, H, W, H))]; p = np.median(l[y0:y1, x0:x1].reshape(-1, 3), 0); want = np.array([1, .965 - .13 * glow, .915 - .33 * glow]); g = want / p; g = g ** firm; g *= (p @ [.2126, .7152, .0722]) / ((p * g) @ [.2126, .7152, .0722]); l = l * g.astype(np.float32)
    l = l * 2 ** ev; lab = np.cbrt(np.maximum(l @ M1.T.astype(np.float32), 0)) @ M2.T.astype(np.float32); L, a, b = lab[..., 0], lab[..., 1], lab[..., 2]
    L = np.where(L > .8, .8 + (1 - np.exp(-(L - .8) / .2)) * .2, L)                   # highlights roll off instead of burning out
    L = L + lift * (1 - L.clip(0, 1)) ** 4; L = L + contrast * (L - .5) * (1 - np.abs(2 * L - 1)).clip(0, 1)
    C = np.hypot(a, b); h = np.degrees(np.arctan2(b, a)) % 360
    for mid, wide, shift, mul in hue: d = np.abs((h - mid + 180) % 360 - 180); k = np.cos(np.minimum(d / wide, 1) * np.pi / 2) ** 2; h = h + shift * k; C = C * (1 - (1 - mul) * k)
    if rust != 1: d = np.abs((h - 34 + 180) % 360 - 180); k = np.cos(np.minimum(d / 34, 1) * np.pi / 2) ** 2; h = h + 12 * (1 - rust) / .25 * k; C = C * (1 - (1 - rust) * k)      # varnished wood: brown, not red
    C = C * chroma; C = np.where(C > .12, .12 + (C - .12) * .82, C); r = np.radians(h); a, b = C * np.cos(r), C * np.sin(r); b = b + warm * .016 * (.35 + L) ; a = a + warm * .003
    o = np.stack([L, a, b], -1) @ I2.T.astype(np.float32); o = gam(np.maximum((o ** 3) @ I1.T.astype(np.float32), 0)); return o.clip(0, 1)
def region(shape, g):
    H, W = shape; m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
    if isinstance(g, list): d.polygon([(x / 100 * W, y / 100 * H) for x, y in g], fill=255)
    elif len(g) == 5: d.line([(g[0] / 100 * W, g[1] / 100 * H), (g[2] / 100 * W, g[3] / 100 * H)], fill=255, width=9)
    else: d.rectangle([g[0] / 100 * W, g[1] / 100 * H, g[2] / 100 * W, g[3] / 100 * H], fill=255)
    return np.asarray(m) > 0
def work_one(n):
    kind, number = ORIGINALS[R[n]['src']][0], ORIGINALS[R[n]['src']][1:]; f = glob.glob({'h': f'originals/edited/*{number}-HDR.jpg', 'e': f'originals/edited/*{number}.jpg', 'r': f'originals/raw/*{number}.JPG', 'd': f'originals/helicam/*_{number}_D.JPG'}[kind])[0]
    im = ImageOps.exif_transpose(Image.open(f)).convert('RGB'); im.thumbnail((3000, 3000), Image.LANCZOS); im.save(f'w/{R[n]["src"]}.png', compress_level=1)      # no camera or location data goes along
def clean_one(n):
    from lama import clean
    r = R[n]
    if not r.get('gone'): return
    a = np.asarray(Image.open(f'w/{r["src"]}.png').convert('RGB'))
    for g in r['gone']: a = clean(a, region(a.shape[:2], g), side=r.get('side', 768))
    Image.fromarray(a).save(f'c/{n}.png', compress_level=1); print(n, 'cleaned', round(time.time() - t0), 's', flush=True)
def look_one(n):
    r = R[n]; f = f'c/{n}.png' if r.get('gone') and os.path.exists(f'c/{n}.png') else f'w/{r["src"]}.png'; a = np.asarray(Image.open(f).convert('RGB')).astype(np.float32); H, W = a.shape[:2]
    if r.get('quiet'): a = cv2.fastNlMeansDenoisingColored(a.astype(np.uint8), None, 4, 6, 5, 15).astype(np.float32)
    if r.get('up'):
        (ax, ay, bx, by), (cx, cy, ex, ey) = r['up']; s = lambda x, y: (x / 100 * W, y / 100 * H); at = lambda x0, y0, x1, y1, y: x0 + (x1 - x0) * (y - y0) / (y1 - y0); l0, l1, r0, r1 = at(ax, ay, bx, by, 0), at(ax, ay, bx, by, 100), at(cx, cy, ex, ey, 0), at(cx, cy, ex, ey, 100); lm, rm = (l0 + l1) / 2, (r0 + r1) / 2
        a = cv2.warpPerspective(a, cv2.getPerspectiveTransform(np.float32([s(l0, 0), s(r0, 0), s(r1, 100), s(l1, 100)]), np.float32([s(lm, 0), s(rm, 0), s(rm, 100), s(lm, 100)])), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    o = look(a / 255, **{k: v for k, v in r.items() if k not in ('src', 'crop', 'gone', 'up', 'tall', 'sizes')}); x0, y0, x1, y1 = [int(round(v / 100 * s)) for v, s in zip(r['crop'], (W, H, W, H))]; o = o[y0:y1, x0:x1]; w, h = x1 - x0, y1 - y0; want = .75 if r.get('tall') else 16 / 9 if r.get('sizes') else 1.5;
    if abs(w / h - want) > .004:      # the exact shape, trimmed evenly
        if w / h > want: k = int(round(h * want)); o = o[:, (w - k) // 2:(w - k) // 2 + k]
        else: k = int(round(w / want)); o = o[(h - k) // 2:(h - k) // 2 + k]
    Image.fromarray((o * 255 + .5).astype(np.uint8)).save(f'o/{n}.png', compress_level=1)
def web_one(n):
    r = R[n]; im = Image.open(f'o/{n}.png'); sizes = r.get('sizes') or ((960, 640) if r.get('tall') else (1400, 800)); out = []
    for w in sizes:
        h = round(w * im.height / im.width); k = im.resize((w, h), Image.LANCZOS); a = np.asarray(k).astype(np.float32); a = a + (a - cv2.GaussianBlur(a, (0, 0), .9)) * .35; k = Image.fromarray(a.clip(0, 255).astype(np.uint8)); f = f'{OUT}{n}-{w}.webp'; q = 74 if w > 1000 else 76; k.save(f, quality=q, method=6); out.append(f'{w}: {os.path.getsize(f) // 1024} KB')
    return n + '  ' + ', '.join(out)
if __name__ == '__main__':
    for d in ('w', 'c', 'o'): os.makedirs(d, exist_ok=True)
    what, names = sys.argv[1], sys.argv[2:] or list(R)
    if what == 'clean': [clean_one(n) for n in names]
    else:
        with ProcessPoolExecutor(3) as e:
            for x in e.map({'work': work_one, 'look': look_one, 'web': web_one}[what], names): x and print(x)
    print(what, len(names), round(time.time() - t0), 's')
