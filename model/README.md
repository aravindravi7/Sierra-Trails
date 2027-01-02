# The villa, measured and taken apart

This folder makes the pictures of the Weekend Kit (`prototypes/kit.html`). They all belong to one drone photo from December 2026, number 0099. Where that photo shows a surface, the kit uses the photo. What it can't show comes from a 3D model of the villa, built in code with Blender as a Python module.

## How it was measured

- **Outside:** 80 daylight drone photos were matched to each other, which gives the exact position of every camera and a cloud of a million points. The photos agree to about 0.7 pixels, a few millimetres at the house. Metres come from the positions the drone recorded, and are good to about one percent.
- **Inside:** about 190 of the room photos were matched in the same way and tied to the windows, which are measured from outside. Most inner walls are known to 3 to 6 cm. The floor plan is at the top of `rooms.py`, with how sure each wall is.
- **Night:** one night photo from nearly the same direction was matched too. Its light is carried over to photo 0099, so every lamp outside is where it really is.

`cameras.json` holds the 80 camera positions in metres from the middle of the house. It says nothing about where on Earth the house stands.

## What is guesswork

No photo shows the kitchen, so its cupboards and floor are plain guesses. The backs of furniture, the tops of wardrobes and the inside of walls are guesses too. Where the house hides the hillside from every drone photo, the gaps are filled with pieces of the same slope from nearby. Two people were retouched out of the drone photos.

## Make the pictures again

You need the original photos, which are not in this repository: put the drone photos in `photos/helicam` and the edited ones in `photos/edited`.

```bash
cd model
python3.13 -m venv venv
venv/bin/pip install bpy==5.3.1 numpy scipy pillow opencv-python-headless pymatting
mkdir -p work out clean check
venv/bin/python clean.py
venv/bin/python trees.py
venv/bin/python passes.py rays full roof loft stairs first first_cut ground+terrace ground_cut+terrace canopy site
venv/bin/python passes.py day roof loft stairs first first_cut ground+terrace ground_cut+terrace canopy site
./lamps.sh
venv/bin/python folk.py
venv/bin/python finish.py
```

Two steps of the full chain need the survey's point cloud, which is too large for this repository: the empty hillside (`hillside_*.py`) and the night view (`night.py`). Their results are kept here as `hillside.webp` and `night.webp`, so `finish.py` works without them.

| File | What it holds |
| --- | --- |
| `plan.py`, `roofgeo.py` | Measured levels, walls, openings and roof |
| `shell.py` | The outside: roof, loft, stairs, both floors, garden and their lamps |
| `rooms.py` | The rooms with their furniture and lamps |
| `parts.py`, `kit3d.py` | Shared pieces and Blender helpers |
| `people.py`, `folk.py` | The scale figures, 1.60 to 1.77 m tall, and where they stand |
| `shell_tex.py`, `rooms_tex.py`, `tex/` | Materials cut from the photos |
| `survey.py` | Measuring tools: where a point lands in a photo, and where a pixel is in the world |
| `merge.py`, `finish.py`, `pack.py` | Photo and model become one, and the web files with `prototypes/shared/kit.js` |
