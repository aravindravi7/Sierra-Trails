"""Turns the finished renders in model/out into the pictures prototypes/kit.html loads.

    venv/bin/python export.py            # everything
    venv/bin/python export.py kit-stack  # only the files whose names contain this
"""
import os
import sys
from concurrent.futures import ThreadPoolExecutor

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out')
MEDIA = os.path.join(HERE, '..', 'prototypes', 'media')
ROOMS = ['dim', 'loft', 'living', 'bed1', 'bed2', 'bunk', 'sunken', 'bed3', 'bed4', 'pool']


def save(source, name, width, quality, box=None):
    """box crops first: left, top, right and bottom as shares of the picture."""
    picture = Image.open(os.path.join(OUT, source)).convert('RGBA')
    if box:
        picture = picture.crop(tuple(round(share * size) for share, size in zip(box, picture.size * 2)))
    if picture.width != width:
        picture = picture.resize((width, round(picture.height * width / picture.width)), Image.LANCZOS)
    picture.save(os.path.join(MEDIA, name), quality=quality, alpha_quality=80, method=6)


jobs = []
for time in ('day', 'night'):
    jobs += [(f'hero_{time}.png', f'kit-{time}-1400.webp', 1400, 78), (f'hero_{time}.png', f'kit-{time}-800.webp', 800, 72)]
for n in range(1, 73):
    jobs.append((f'seq/{n:04d}.png', f'kit-seq-{n:02d}.webp', 1000, 62))
    if n % 2:  # phones load half the frames
        jobs.append((f'seq/{n:04d}.png', f'kit-sm-{(n + 1) // 2:02d}.webp', 640, 58))
# If this crop changes, the SPOTS in kit.html must change with it.
jobs += [(f'stack_{room}.png', f'kit-stack-{room}.webp', 900, 74, (0.12, 0.03, 0.88, 0.97)) for room in ROOMS]
# The same goes for this one and the ARRIVALS.
jobs += [(f'people_{n:02d}.png', f'kit-people-{n:02d}.webp', 1100, 70, (0.02, 0.14, 0.98, 0.9)) for n in range(1, 17)]
jobs += [
    ('jeep.png', 'kit-jeep.webp', 700, 80),
    ('hero_day.png', 'kit-step-pool.webp', 720, 80, (0.09, 0.40, 0.45, 0.68)),
    ('hero_day.png', 'kit-step-house.webp', 720, 80, (0.40, 0.28, 0.76, 0.56)),
]
jobs = [job for job in jobs if len(sys.argv) < 2 or any(part in job[1] for part in sys.argv[1:])]

with ThreadPoolExecutor(3) as pool:
    list(pool.map(lambda job: save(*job), jobs))
print(f'{len(jobs)} pictures written')
