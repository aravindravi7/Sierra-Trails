"""Materials for rooms.py, cut from the owner's photos (straightened pieces in check/r/t, made with the solved indoor cameras) and made to repeat. Writes tex/r_*.png. Run once with venv/bin/python."""
import numpy as np, cv2
from PIL import Image
H = __import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/'; T = H + 'check/r/t/'; O = H + 'tex/r_'; rng = np.random.default_rng(7)
rd = lambda n: np.asarray(Image.open(T + n + '.jpg').convert('RGB')).astype(np.float32)
def wr(n, a): Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(O + n + '.png'); print(n, a.shape[1::-1], np.round(a.reshape(-1, a.shape[2])[:, :3].mean(0)))
def flat(a, s): b = cv2.GaussianBlur(a, (0, 0), s, borderType=cv2.BORDER_REFLECT); return a / np.maximum(b, 4) * a.reshape(-1, 3).mean(0)     # takes the uneven light out
def grade(a, rgb, sat=1., con=1.):
    m = a.reshape(-1, 3).mean(0); g = a.mean(2, keepdims=True); a = g + (a - g) * sat; a = a / np.maximum(a.reshape(-1, 3).mean(0), 1); return (1 + (a - 1) * con) * np.array(rgb, np.float32)
def mirror(a): a = np.concatenate([a, a[:, ::-1]], 1); return np.concatenate([a, a[::-1]], 0)
def noise(h, w, scales, amps):
    o = np.zeros((h, w), np.float32)
    for s, k in zip(scales, amps):
        n = rng.normal(size=(max(2, round(h / s)), max(2, round(w / s)))).astype(np.float32); n = np.tile(n, (3, 3)); b = cv2.resize(n, (3 * w, 3 * h), interpolation=cv2.INTER_CUBIC)[h:2 * h, w:2 * w]; o += k * b
    return o
# ---- timber-look planks 200 x 1200 mm, cut one by one from photo 06876
a = flat(rd('pl'), 70); R = [8 + 65.8 * k for k in range(11)]
P = [(0, 50, 435), (2, 40, 424), (4, 74, 458), (8, 109, 494), (1, 238, 560), (3, 283, 598), (5, 2, 330), (6, 259, 598), (7, 2, 382), (9, 318, 598)]
pl = [cv2.resize(a[round(R[r]) + 2:round(R[r + 1]) - 2, x0 + 2:x1 - 2], (400, 66), interpolation=cv2.INTER_CUBIC) for r, x0, x1 in P]
def floor(rows, cols, rgb, seed, con=1.15, sat=.95):
    g = np.random.default_rng(seed); im = np.zeros((rows * 66, cols * 400, 3), np.float32); last = -1
    for r in range(rows):
        off = int(g.choice([0, 133, 266]) + g.integers(-30, 30)); row = []
        for c in range(cols):
            k = int(g.integers(len(pl))); k = (k + 1) % len(pl) if k == last else k; last = k; p = pl[k].copy(); p = p[:, ::-1] if g.random() < .5 else p; p = p[::-1] if g.random() < .5 else p; p *= g.uniform(.90, 1.09); p[:1] *= .72; p[-1:] *= .86; p[:, :2] *= .66; row.append(p)
        im[r * 66:(r + 1) * 66] = np.roll(np.concatenate(row, 1), off, 1)
    return grade(im, rgb, sat, con)
wr('planks', floor(20, 4, (137, 95, 64), 3)); wr('planks_g', floor(16, 3, (158, 112, 74), 9, 1.25)); wr('planks_dark', floor(12, 3, (58, 30, 22), 5, 1.2, .9))
# ---- large slate-look tiles 600 x 1200 with sandy joints (bedrooms, bunk room); olive-brown ones on the ground floor; sizes read off the straightened floors
def tiles(nx, ny, w, h, rgb, joint, amp, tone, px=.004):
    W, Hh = round(w / px), round(h / px); im = np.zeros((ny * Hh, nx * W, 3), np.float32); n = noise(ny * Hh, nx * W, (90, 34, 12, 4, 1.5), (.35, .3, .2, .12, .1)) * amp
    im[:] = np.array(rgb, np.float32) * (1 + n[..., None]) + noise(ny * Hh, nx * W, (60, 18), (1, .6))[..., None] * np.array(tone, np.float32)
    for j in range(ny):
        for i in range(nx): im[j * Hh:(j + 1) * Hh, i * W:(i + 1) * W] *= rng.uniform(.94, 1.06)
    for i in range(nx): im[:, i * W:i * W + 2] = joint
    for j in range(ny): im[j * Hh:j * Hh + 2] = joint
    return im
wr('slate', tiles(4, 2, .6, 1.2, (69, 71, 73), (116, 98, 77), .06, (1.5, 1.5, 1.2))); wr('gtile', tiles(4, 2, .6, 1.2, (104, 92, 68), (62, 52, 38), .05, (4, 2.5, .5))); wr('btile', tiles(4, 4, .6, .6, (110, 106, 98), (70, 66, 58), .05, (2, 2, 1))); wr('rtile', tiles(4, 4, .6, .6, (134, 84, 58), (80, 52, 38), .07, (6, 3, 1))); wr('wtile', tiles(4, 4, .6, .6, (196, 190, 180), (150, 144, 134), .03, (2, 2, 2)))
# ---- rug, copper wall, headboard, upholstery
k = rd('kilim6885'); M = cv2.getPerspectiveTransform(np.float32([(0, 0), (400, 0), (400, 640), (0, 640)]), np.float32([(37, 44), (298, 61), (306, 471), (48, 455)])); k = cv2.warpPerspective(k, M, (400, 640), flags=cv2.WARP_INVERSE_MAP | cv2.INTER_CUBIC); wr('kilim', grade(k, (176, 128, 108), .8, 1.1))
c = rd('copper'); wr('copper', cv2.resize(c, (1512, 1116), interpolation=cv2.INTER_CUBIC))
h = flat(rd('head4')[2:112, 4:-4], 60); h = np.concatenate([h, h[::-1]], 0); wr('head', grade(h, (158, 155, 156), .12, 1.25)); wr('head_g', grade(h, (172, 168, 167), .15, 1.25))
p = rd('pattern_a')[3:-3, 3:-3]; wr('pattern', cv2.resize(grade(flat(p, 60), (64, 88, 96), 1.0, 1.05), None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)[:, :])
# ---- marbles, without taps and lamps
g = rd('marble_green')[170:520, 20:190]; wr('green', mirror(grade(flat(g, 90), (46, 80, 70), 1., 1.3))); g = rd('marble_black')[30:160, 120:280]; wr('black', mirror(grade(flat(g, 90), (48, 46, 50), .9, 1.1))); g = rd('marble_blue')[120:280, 30:300]; wr('blue', mirror(grade(flat(g, 110), (96, 124, 136), 1., 1.)))
g = rd('marble_ochre')[30:170, 4:72]; wr('ochre', mirror(grade(flat(g, 40), (150, 126, 80), .9, 1.6))); g = rd('marble_grey')[150:370, 10:215]; wr('grey', mirror(grade(flat(g, 60), (112, 112, 112), .7, 1.5))); g = rd('marble_beige')[40:200, 112:218]; wr('beige', mirror(grade(flat(g, 60), (190, 174, 146), .8, 1.4)))
# ---- woods, grain along the picture's width
t = flat(rd('teak')[6:-6, 46:-5], 60); t = np.concatenate([t, t[::-1]], 1); t = np.rot90(t).copy(); t = np.concatenate([t, t[:, ::-1]], 1)
wr('teak', grade(t, (158, 100, 58), .95, 1.5)); wr('teak_d', grade(t, (122, 70, 42), .95, 1.7)); wr('red', grade(t, (110, 54, 33), .9, 2.0)); wr('plinth', grade(t, (90, 42, 27), .9, 2.2)); wr('slats', grade(t, (72, 30, 21), .9, 2.4)); wr('walnut', grade(t, (74, 42, 28), .9, 2.0)); wr('mahog', grade(t, (72, 26, 26), .8, 2.2))
# ---- black lattice chairs (rounded holes), as a picture with holes
n = 260; pts = rng.uniform(0, n, (70, 2)); 
for _ in range(3):
    yy, xx = np.mgrid[0:n, 0:n]; d = np.stack([np.hypot((xx - x + n / 2) % n - n / 2, (yy - y + n / 2) % n - n / 2) for x, y in pts]); own = d.argmin(0); pts = np.array([[(x + ((xx[own == i] - x + n / 2) % n - n / 2).mean()) % n, (y + ((yy[own == i] - y + n / 2) % n - n / 2).mean()) % n] for i, (x, y) in enumerate(pts)])
s = np.sort(np.stack([np.hypot((xx - x + n / 2) % n - n / 2, (yy - y + n / 2) % n - n / 2) for x, y in pts]), 0); al = np.clip((7.5 - (s[1] - s[0])) / 2, 0, 1); im = np.zeros((n, n, 4), np.float32); im[..., :3] = 22; im[..., 3] = al * 255; Image.fromarray(im.astype(np.uint8)).save(O + 'lattice.png'); print('lattice', al.mean())
s = rd('stonewall'); wr('stone', mirror(grade(flat(s, 80), (112, 101, 90), .5, .75)))

# ---- rosewood stripes (pit table) and the ribbed panelling of the living room
b = grade(t, (150, 84, 42), .95, 1.8); y = 0; g = np.random.default_rng(4)
while y < b.shape[0]: h_ = int(g.integers(9, 26)); b[y:y + h_] *= np.array([(1.12, 1.1, 1.05), (.42, .36, .36)][int(g.integers(2))], np.float32); y += h_
wr('rosewood', b)
v = np.rot90(grade(t, (84, 54, 38), .9, 1.8)).copy()[:720, :120]; n = 120; k = np.arange(n) % 10; v *= np.where(k < 2, .35, np.where(k < 4, .8, np.where(k > 8, .7, 1.1)))[None, :v.shape[1], None]; wr('ribs', v)
