"""Puts finished pictures into the website: trims each to its own box, writes two sizes, and lists them in shared/kit.js in photo pixels."""
import sys, os, json; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import numpy as np
from PIL import Image
OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/prototypes/'; CROP = (3900, 0, 7700, 3000); S = 2
def put(name, im, at=CROP[:2], scale=S, q=80, small=.62, files=None, table=None):
    """im = RGBA or RGB array or image; at = photo pixel of its top left corner; scale = photo pixels per picture pixel"""
    im = Image.fromarray(im) if isinstance(im, np.ndarray) else im; x, y = at
    if im.mode == 'RGBA':
        b = im.getchannel('A').point(lambda v: 255 if v > 3 else 0).getbbox(); b = (max(0, b[0] - 2), max(0, b[1] - 2), min(im.width, b[2] + 2), min(im.height, b[3] + 2)); im = im.crop(b); x, y = x + b[0] * scale, y + b[1] * scale
        a = np.asarray(im).copy(); a[a[..., 3] == 0] = 0; im = Image.fromarray(a)
    w, h = im.width * scale, im.height * scale; out = {}
    for tag, k in (('l', 1), ('s', small)):
        f = f'media/kit-{name}-{tag}.webp'; z = im if k == 1 else im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS); z.save(OUT + f, quality=q, method=5, alpha_quality=90); out[tag] = f
    table[name] = dict(x=round(x), y=round(y), w=round(w), h=round(h), small=out['s'], large=out['l']); print(f'{name:12s} {im.size} {os.path.getsize(OUT + out["l"]) // 1024} KB / {os.path.getsize(OUT + out["s"]) // 1024} KB')
def write(table, people):
    rows = ',\n'.join(f"  {json.dumps(k) if '-' in k else k}: {{ x: {v['x']}, y: {v['y']}, w: {v['w']}, h: {v['h']}, small: '{v['small']}', large: '{v['large']}' }}" for k, v in table.items()); folk = ',\n'.join(f"  {{ x: {p['x']}, y: {p['y']}, w: {p['w']}, h: {p['h']}, src: '{p['src']}' }}" for p in people)
    open(OUT + 'shared/kit.js', 'w').write(f"""// The pieces of the weekend kit, made by model/pack.py. Places and sizes are in pixels of the drone photo, 8064 × 4536.
// Where the camera could see a piece it is cut from the photo itself. What the photo can't show comes from the 3D model,
// which was measured from 80 drone photos.
export const pictures = {{
{rows},
}};

/** Scale figures, in the order they arrive. */
export const people = [
{folk},
];
""")
