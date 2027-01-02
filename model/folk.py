"""The sixteen figures, each on its own with its shadow, as seen by photo 0099. -> prototypes/media/kit-person-NN.webp and work/folk.json"""
import sys, os, json, time; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from people import *; from PIL import Image
import shell
OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/prototypes/media/'; t0 = time.time(); start(); shell.light(); DK, CP, BL, YD, LW = 1.79, 1.85, -1.185, -1.42, .84; WA = 1.75
# in the order they arrive: (place, turn, pose, kind, height, what catches the shadow)
WHO = [
  ((-19.6, 1.02, CP), 180, 'edge', 'woman', 1.62, 'pool'), ((-20.9, -1.5, WA - 1.32), 20, 'splash', 'man', 1.74, 'pool'), ((-6.55, -4.72, BL), 158, 'wave', 'woman', 1.63, 'balcony'), ((-21.7, 2.45, DK), 250, 'talk', 'man', 1.75, 'deck'),
  ((-20.9, 2.62, DK), 90, 'hips', 'woman', 1.60, 'deck'), ((-18.9, -1.9, WA - 1.28), 150, 'water', 'woman', 1.62, 'pool'), ((-3.1, -4.75, 1.93), 165, 'lean', 'man', 1.76, 'loft'), ((-18.5, 1.75, DK), 200, 'run', 'kid', 1.18, 'deck'),
  ((-20.75, 1.02, CP), 175, 'edge', 'man', 1.74, 'pool'), ((1.35, -4.72, BL), 178, 'lean', 'woman', 1.63, 'balcony'), ((-25.3, 2.9, DK), 230, 'cheer', 'woman', 1.63, 'deck'), ((2.55, -4.8, 1.93), 190, 'cheer', 'woman', 1.64, 'loft'),
  ((-19.3, -.4, WA - .92), 230, 'splash', 'kid', 1.2, 'pool'), ((-9.15, 7.95, YD), 265, 'play', 'man', 1.77, 'yard'), ((-7.05, 6.6, YD), 60, 'play', 'kid', 1.3, 'yard'), ((-23.6, 2.5, DK), 215, 'walk', 'man', 1.74, 'deck')]
catch = paint('catcher', '#bbbbbb', .9); G = {}
def ground(kind, p):
    """a small floor that only shows the shadow, and holds back what is under it"""
    x, y, z = p; z = {'pool': WA}.get(kind, z if kind != 'seat' else 1.60); o = mesh('floor', [(x - 1.6, y - 1.5, z), (x + 1.8, y - 1.5, z), (x + 1.8, y + 1.9, z), (x - 1.6, y + 1.9, z)], [(0, 1, 2, 3)], catch, 'floor'); o.is_shadow_catcher = True; o.hide_render = False; return o
done = []; scene = bpy.context.scene; FULL = np.load(HERE + 'work/rays-full.npz')['D']
for i, (p, turn, pose, kind, h, where) in enumerate(WHO, 1):
    for c in ('people', 'floor'):
        for o in list(col(c).objects): bpy.data.objects.remove(o)
    f = figure(f'p{i}', p, turn, pose, kind, h); z0 = p[2]; u = S.project('0099', [(p[0] + a, p[1] + b, max(z0, WA if where == 'pool' else z0) + c) for a in (-1.0, 1.1) for b in (-1., 1.2) for c in (0, 2.0)]); x0, y0 = np.floor(u.min(0) / 4).astype(int) * 4; x1, y1 = np.ceil(u.max(0) / 4).astype(int) * 4
    fl = ground(where, p)
    for o in [o for o in scene.objects if o.type == 'CAMERA']: bpy.data.objects.remove(o)
    camera('0099', int(x1 - x0) // 2, (int(x0), int(y0), int(x1), int(y1)))
    if where == 'pool':    # only what is above the water shows
        b = f.modifiers.new('cut', 'BOOLEAN'); k = box('wet', p[0] - 2, p[0] + 2, p[1] - 2, p[1] + 2, -3, WA, None, 'cutter', turn=False); k.hide_render = True; b.object = k; b.operation = 'DIFFERENCE'; b.solver = 'FLOAT' if pose != 'edge' else 'FLOAT'
        if pose == 'edge': f.modifiers.remove(b)
    render(f'work/p{i}.png', show=['people', 'floor'], spp=40); im = Image.open(HERE + f'work/p{i}.png').convert('RGBA'); a = np.asarray(im).copy()
    # rails, glass frames and eaves that stand nearer to the camera pass in front
    far = float(np.linalg.norm(np.array([p[0], p[1], p[2] + .8]) - np.array(S.CAM['0099']['C']))); h_, w_ = a.shape[:2]; gx, gy = (np.arange(w_) * 2 + x0 - 3900) // 2, (np.arange(h_) * 2 + y0) // 2
    if x0 > 3900 and where in ('balcony', 'loft', 'yard'):
        near = np.nan_to_num(FULL[np.clip(gy, 0, 1499)][:, np.clip(gx, 0, 1899)], nan=1e9) < far - .2; import cv2; hide = cv2.GaussianBlur(near.astype(np.float32), (0, 0), .7); a[..., 3] = (a[..., 3] * (1 - hide)).astype(np.uint8)
    a[a[..., 3] < 8] = 0; im = Image.fromarray(a); b = im.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox(); im = im.crop(b); n = f'kit-person-{i:02d}.webp'; im.save(OUT + n, quality=84, method=5, alpha_quality=90); done.append(dict(x=int(x0 + b[0] * 2), y=int(y0 + b[1] * 2), w=im.width * 2, h=im.height * 2, src='media/' + n)); print(i, where, im.size, os.path.getsize(OUT + n), round(time.time() - t0), 's', flush=True)
json.dump(done, open(HERE + 'work/folk.json', 'w'))
