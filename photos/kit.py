"""The Weekend Kit's own photo without the parked trucks, the blue tin roof and the building rubble.
kit.py photo -> model/clean/0099.png, kit.py hillside -> hillside.png (the untouched ones are kept beside them as *.before.png)."""
import shutil; from make import *; from lama import clean; from scipy import ndimage as ndi
K = '../model/'
def first(f):
    b = f.replace('.png', '.before.png')
    if not os.path.exists(b): shutil.copy(f, b)
    return b
# polygons in the photo's own pixels
ROOF = [(5335, 570), (5440, 470), (5620, 500), (5770, 495), (5800, 545), (5860, 545), (5865, 600), (5940, 690), (5930, 740), (5700, 770), (5640, 745), (5480, 660)]
YARD = [[(7290, 1620), (7540, 1610), (7660, 1680), (7700, 1850), (7745, 1960), (7745, 2060), (7640, 2120), (7420, 2090), (7330, 1900)],                # pickup
        [(7195, 1790), (7300, 1790), (7365, 1880), (7400, 1970), (7420, 2080), (7330, 2160), (7190, 2150), (7070, 2070), (7060, 1980), (7130, 1900)], [(6955, 1830), (7015, 1840), (7030, 1990), (6960, 1960)],        # car
        [(7400, 1210), (7480, 1205), (7600, 1390), (7575, 1480), (7400, 1400)], [(7320, 1355), (7440, 1355), (7440, 1400), (7320, 1400)],                                                                                                 # white sheet
        [(7360, 1430), (7560, 1430), (7670, 1560), (7630, 1660), (7560, 1650), (7360, 1640)], [(7000, 1195), (7170, 1190), (7170, 1310), (7010, 1320)],                                    # slabs, panel
        [(7660, 1750), (7880, 1750), (7880, 1950), (7730, 1960), (7650, 1860)], [(7800, 1930), (7960, 1930), (7960, 2070), (7800, 2070)], [(7690, 1990), (7920, 2010), (7930, 2150), (7790, 2190), (7690, 2200)]]   # slabs, tyre, blocks
REST = [[(2470, 2935), (2610, 2935), (2610, 3060), (2490, 3060)]]                                                                                                                                                          # blue cloth
def mask(shape, polys, f=1., off=(0, 0)):
    m = Image.new('L', (shape[1], shape[0]), 0); d = ImageDraw.Draw(m)
    for p in polys: d.polygon([((x - off[0]) * f, (y - off[1]) * f) for x, y in p], fill=255)
    return np.asarray(m) > 0
part = sys.argv[1]
if part == 'photo':
    f = K + 'clean/0099.png'; a = cv2.cvtColor(cv2.imread(first(f)), cv2.COLOR_BGR2RGB); L = np.load(K + 'work/rays-full.npz')['L']; house = np.zeros(a.shape[:2], bool); h2 = ndi.binary_dilation((L >= 0) & (L != 6), iterations=3); house[:3000, 3900:7700] = np.repeat(np.repeat(h2, 2, 0), 2, 1)
    for p in [ROOF, *YARD, *REST]: a = clean(a, mask(a.shape[:2], [p]) & ~house, pad=1.3, side=896); print('photo', round(time.time() - t0), 's', flush=True)
    # the last sliver of blue between the two roofs: real hillside from just above it
    m = np.zeros((260, 620), np.uint8); cv2.fillPoly(m, [np.array([(120, 100), (160, 96), (250, 136), (318, 164), (400, 136), (472, 110), (478, 140), (315, 199), (222, 163), (126, 125)])], 255); m = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), .8)[..., None]; w = a[540:800, 5440:6060].astype(np.float32); a[540:800, 5440:6060] = (w * (1 - m) + a[470:730, 5426:6046] * .97 * m).clip(0, 255)
    cv2.imwrite(f, cv2.cvtColor(a, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_PNG_COMPRESSION, 1])
else:
    f = K + 'hillside.png'; b = np.asarray(Image.open(first(f)).convert('RGB')); HID = [(5335, 540), (5420, 470), (5770, 495), (5860, 545), (5880, 600), (5960, 690), (5960, 790), (5860, 860), (5800, 860), (5790, 800), (5640, 745), (5480, 660)]
    for p in [HID, *YARD]: b = clean(b, mask(b.shape[:2], [p], .5, (3900, 0)), pad=1.3, side=896); print('hillside', round(time.time() - t0), 's', flush=True)
    Image.fromarray(b).save(f)
print(part, 'done', round(time.time() - t0), 's')
