"""Takes people out of two drone photos. Writes clean/0099.png and clean/0079.png, which survey.photo() prefers over the originals."""
import glob, numpy as np, cv2
D = __import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/photos/helicam/'; rd = lambda n: cv2.imread(glob.glob(f'{D}*_{n}_D.JPG')[0]).astype(np.float32)
def poly(shape, pts): m = np.zeros(shape[:2], np.uint8); cv2.fillPoly(m, [np.round(np.array(pts)).astype(np.int32)], 1); return m
def fill(a, pts, dx, dy, soft=3, keep=None):
    """replace a polygon by what lies (dx, dy) away, matching brightness at its rim"""
    m = poly(a.shape, pts); src = np.roll(a, (-dy, -dx), (0, 1)); ring = cv2.dilate(m, np.ones((9, 9))) - m; r = ring > 0
    if keep is not None: k = poly(a.shape, keep); r &= k == 0
    src = src + (np.median(a[r], 0) - np.median(src[r], 0)) * .5; w = cv2.GaussianBlur(cv2.dilate(m, np.ones((3, 3))).astype(np.float32), (0, 0), soft)
    if keep is not None: w *= 1 - cv2.GaussianBlur(k.astype(np.float32), (0, 0), 1)
    return a * (1 - w[..., None]) + src * w[..., None]
# 0099: crop coordinates of the zoomed view were 2 x, from (5950, 2250)
P = lambda *q: [(5950 + x / 2, 2250 + y / 2) for x, y in q]
a = rd('0099'); o = a.copy()
a = fill(a, P((428, 700), (520, 700), (524, 800), (492, 806), (478, 960), (396, 960), (402, 800)), 75, -30)                       # the person: deck boards from the right
a = fill(a, P((467, 684), (490, 684), (468, 866), (445, 866)), 11, -88, .8)                                                              # the post again, from further up
a = fill(a, P((694, 560), (826, 560), (826, 652), (694, 652)), -75, 30, keep=P((733, 540), (757, 540), (747, 670), (723, 670)))       # the shoes
cv2.imwrite('clean/0099.png', a.clip(0, 255).astype(np.uint8)); v = np.concatenate([o[2450:2800, 6050:6420], a[2450:2800, 6050:6420]], 1)
k = 1800 / 1400; Q = lambda *q: [(5600 + x * k, 2700 + y * k) for x, y in q]
b = rd('0079'); o = b.copy(); R = lambda *q: [(5600 + x / 1.3, 3150 + y / 1.3) for x, y in q]; g = lambda v: int(round(v / 1.3))
b = fill(b, R((300, 148), (354, 148), (376, 206), (300, 220)), g(80), g(-5), 1.5); b = fill(b, R((300, 218), (376, 208), (378, 348), (300, 348)), g(-166), 0, 2); b = fill(b, R((241, 196), (302, 196), (302, 348), (241, 348)), g(-112), g(9), 1.5); b = fill(b, R((244, 346), (378, 346), (378, 409), (244, 409)), g(118), 0, 2)
cv2.imwrite('clean/0079.png', b.clip(0, 255).astype(np.uint8)); w = np.concatenate([o[3150:3550, 5600:6150], b[3150:3550, 5600:6150]], 1)
h = 700; s = np.concatenate([cv2.resize(v, (round(v.shape[1] * h / v.shape[0]), h)), cv2.resize(w, (round(w.shape[1] * 420 / w.shape[0]), 420), interpolation=cv2.INTER_CUBIC)[:, :1480] if False else np.zeros((h, 10, 3), np.float32)], 1); cv2.imwrite('check/clean.jpg', s); cv2.imwrite('check/clean2.jpg', cv2.resize(w, None, fx=1.3, fy=1.3))
