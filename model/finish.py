"""Make every picture of the weekend kit and hand it to the page. Run with venv/bin/python after passes.py, night.py and folk.py.
While closed, every layer shows the photo itself ('shut' pictures); once it opens it gives way to the measured model ('open' pictures)."""
from merge import *; from pack import put, write, OUT; import json
TAB = {}; FULL = cv2.cvtColor(cv2.imread(path('0099')), cv2.COLOR_BGR2RGB); ORDER = ['roof', 'loft', 'stairs', 'first', 'ground', 'canopy', 'site', 'first_cut', 'ground_cut', 'terrace']; SITE = 6; LAB = np.load('work/rays-full.npz')['L']; HAVE = lambda n: os.path.exists(f'work/day-{n}.png') and os.path.exists(f'work/rays-{n}.npz')
def flat_full(w):
    """the whole photo with the lens bend taken out, w pixels wide"""
    f, cx, cy, k1, k2 = CAM['0099']['p']; s = 8064 / w; h = round(4536 / s); gx, gy = np.meshgrid((np.arange(w) + .5) * s, (np.arange(h) + .5) * s); u, v = (gx - cx) / f, (gy - cy) / f; r = u * u + v * v; q = 1 + k1 * r + k2 * r * r; return cv2.remap(cv2.GaussianBlur(FULL, (0, 0), s / 2.6), (u * q * f + cx - .5).astype(np.float32), (v * q * f + cy - .5).astype(np.float32), cv2.INTER_CUBIC)
soft = lambda m, s=.8: cv2.GaussianBlur(m.astype(np.float32), (0, 0), s)
def shut(*names):
    """the part of the photo that shows these layers"""
    m = np.isin(LAB, [ORDER.index(n) for n in names]); m = ndi.binary_dilation(ndi.binary_closing(m, iterations=1), iterations=1); return IMG, soft(m) * (1 - LEAF)
GR = fit_grade(['first', 'ground', 'site']); print('light of the model set to the photo by', GR)
roof = piece('roof'); loft = piece('loft', photo=False, grade=GR); stairs = piece('stairs', photo=False, grade=GR); canopy = piece('canopy', photo=False, grade=GR); site = piece('site', grade=GR); cut1 = piece('first_cut', photo=False, grade=GR); cut0 = piece('ground_cut+terrace', grade=GR, only=[9]); first = piece('first', photo=False, grade=GR); ground = piece('ground+terrace', photo=False, grade=GR)
# what stands in the garden in front of a wall stays in front of it
DS = np.load('work/rays-site.npz')['D']
def behind(p, name): D = np.load(f'work/rays-{name}.npz')['D']; return (p[0], p[1] * (1 - soft(DS < D - .05, .6)), *p[2:])
stairs, first, ground, cut1, cut0 = behind(stairs, 'stairs'), behind(first, 'first'), behind(ground, 'ground+terrace'), behind(cut1, 'first_cut'), behind(cut0, 'ground_cut+terrace'); loftO = over(stairs[:2], loft[:2]); loftS, firstS, groundS = shut('loft', 'stairs'), over(first[:2], shut('first')), over(ground[:2], canopy[:2], shut('ground', 'canopy', 'terrace')); ONE = np.ones((H, W), np.float32)
# under the back rooms the house stands on the hillside: real rock and earth from the slope beside it
D_ = np.load('work/rays-site.npz')['D']; f_, cx, cy, *_ = CAM['0099']['p']; gx, gy = np.meshgrid((CROP[0] + (np.arange(W) + .5) * 2 - cx) / f_, (CROP[1] + (np.arange(H) + .5) * 2 - cy) / f_); d_ = np.stack([gx, gy, np.ones_like(gx)], -1) @ np.array(CAM['0099']['R']); d_ /= np.linalg.norm(d_, axis=-1, keepdims=True); P_ = np.array(CAM['0099']['C']) + d_ * np.nan_to_num(D_)[..., None]; earth = (np.abs(P_[..., 2] + 1.45) < .03) & (P_[..., 1] > .66) & (P_[..., 1] < 5.3) & (P_[..., 0] > -7.3) & (P_[..., 0] < 7.55)
wide = cv2.resize(FULL[0:3000, 2700:5000], (1150, 1500), interpolation=cv2.INTER_AREA).astype(np.float32); A, B = wide[345:645, 300:880], wide[380:640, 20:600]; A = np.concatenate([A, A[:, ::-1]], 1); A = np.concatenate([A, A[::-1]], 0); B = np.concatenate([B[:, ::-1], B], 1); B = np.concatenate([B, B[::-1]], 0); tile = lambda M, oy, ox: M[(np.arange(H)[:, None] + oy) % M.shape[0], (np.arange(W)[None] + ox) % M.shape[1]]; n_ = cv2.GaussianBlur(np.random.default_rng(4).normal(0, 1, (H, W)), (0, 0), 22); n_ = (n_ / n_.std() * 1.6 + .5).clip(0, 1)[..., None]; rock = tile(A, 40, 120) * n_ + tile(B, 10, 300) * (1 - n_)
e_ = soft(ndi.binary_erosion(earth, iterations=1), 1.2)[..., None]; fall = (.52 + .48 * (np.minimum.reduce([(P_[..., 1] - .68) / .9, (5.3 - P_[..., 1]) / .5, (P_[..., 0] + 7.3) / .5, (7.55 - P_[..., 0]) / .5])).clip(0, 1) ** .7)[..., None]; site = (site[0] * (1 - e_) + rock * fall * .94 * e_, *site[1:])
# the hillside without the house, only where the house and its shade were
hill = np.asarray(Image.open('hillside.webp').convert('RGB')).astype(np.float32); empty, _ = over((hill, ONE), site[:2]); gone = soft(ndi.binary_dilation((LAB >= 0) & (LAB != SITE), iterations=6), 2); plate = (empty, gone)
HOUSE = (LAB >= 0) & (LAB != SITE) | (cut1[1] > .02) | (cut0[1] > .02) | (loftO[1] > .02); trees = (T['fg'].astype(np.float32), LEAF * soft(ndi.binary_dilation(HOUSE, iterations=5), 2.5))
def scene(*layers): return over((IMG, ONE), plate, *layers, trees)[0]
closed = scene(groundS, firstS, loftS, roof[:2]); house = LAB >= 0; print('closed kit against the photo: mean difference', round(float(np.abs(closed - IMG)[house].mean()), 2), 'of 255; pixels off by more than 25:', round(float((np.abs(closed - IMG).max(-1)[house] > 25).mean() * 100), 2), '%')
views = dict(closed=closed, loft=scene(groundS, firstS, loftO), first=scene(groundS, cut1[:2]), ground=scene(cut0[:2])); 
for n, v in views.items(): Image.fromarray(v.clip(0, 255).astype(np.uint8)).save(f'check/v-{n}.jpg', quality=90)
if '--look' in sys.argv: sys.exit()
for w, q in ((2800, 58), (1600, 62)): f = OUT + f'media/kit-photo-{w}.webp'; Image.fromarray(flat_full(w)).save(f, quality=q, method=5); print('photo', w, os.path.getsize(f) // 1024, 'KB')
phone = flat_full(8064)[:, 1900:]
for w, q in ((1500, 56), (900, 58)): f = OUT + f'media/kit-photo-tall-{w}.webp'; Image.fromarray(cv2.resize(cv2.GaussianBlur(phone, (0, 0), 6164 / w / 2.6), (w, round(4536 * w / 6164)), interpolation=cv2.INTER_AREA)).save(f, quality=q, method=6); print('photo for phones', w, os.path.getsize(f) // 1024, 'KB')
for n, p, q in (('plate', plate, 62), ('groundOpen', cut0, 80), ('groundShut', groundS, 66), ('firstOpen', cut1, 80), ('firstShut', firstS, 66), ('canopy', canopy, 76), ('loftOpen', loftO, 80), ('loftShut', loftS, 66), ('roof', roof, 74), ('trees', trees, 66)): put(n, rgba(*p[:2]), q=q, table=TAB)
night = Image.open('night.webp').convert('RGB'); put('night', night, (0, 0), 8064 / night.width, 64, .62, table=TAB)
# a room with its lights on, drawn over the dimmed scene: what the day picture shows, in lamplight
VEIL = np.array([8, 12, 22.]); K = .76; under = dict(loft='loft', court='ground', bed3='ground', sunken='ground', bed4='ground')
for room in ('loft', 'living', 'bed1', 'bed2', 'bunk', 'court', 'bed3', 'sunken', 'bed4'):
    f = f'work/lamp-lit_{room}.png'
    if not os.path.exists(f): print('no lamp picture for', room); continue
    l = np.asarray(Image.open(f).convert('RGB').resize((W, H), Image.LANCZOS)).astype(np.float32) / 255; d = (views[under.get(room, 'first')] * (1 - K) + VEIL * K) / 255; lum = l.max(-1); g = (l / max(.2, np.percentile(lum[lum > .05], 90)) * .9).clip(0, 1); want = 1 - (1 - d) * (1 - g); a = soft((lum / np.percentile(lum[lum > .05], 75) * 1.4).clip(0, 1), 1.2); a[a < .03] = 0; c = ((want - d * (1 - a[..., None])) / np.maximum(a, .03)[..., None]).clip(0, 1) * 255; put('lit-' + room, rgba(c, a), q=72, table=TAB)
folk = json.load(open('work/folk.json')) if os.path.exists('work/folk.json') else []; write(TAB, folk); print('done', round(time.time() - t0), 's')
