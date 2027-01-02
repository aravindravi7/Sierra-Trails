# The villa, measured and taken apart

This folder makes the pictures of the Weekend Kit (`prototypes/kit.html`). They all belong to one drone photo from December 2026, number 0099. Where that photo shows a surface, the kit uses the photo. What it can't show comes from a 3D model of the villa, built in code with Blender as a Python module.

## How it was measured

- **Outside:** 80 daylight drone photos were matched to each other, which gives the exact position of every camera and a cloud of a million points. The photos agree to about 0.7 pixels, a few millimetres at the house. Metres come from the positions the drone recorded, and are good to about one percent. The finished model was then drawn over eight of the photos and its corners compared with the real ones. Where a corner could be matched, the typical (median) distance is 3.3 cm, and 73 % are within 5 cm:

  | Part | Corners matched, of those in view | Median | 80 % within | Worst |
  | --- | --- | --- | --- | --- |
  | Roof | 38 of 70 | 4.5 cm | 6.9 cm | 17 cm |
  | West glass gable | 23 of 23 | 2.8 cm | 3.9 cm | 11 cm |
  | Dormer fronts | 31 of 37 | 4.4 cm | 7.7 cm | 10 cm |
  | East gable and its balcony | 13 of 16 | 1.9 cm | 8.6 cm | 20 cm |
  | First-floor windows | 13 of 20 | 2.5 cm | 3.5 cm | 17 cm |
  | Front balcony | 32 of 35 | 2.0 cm | 3.4 cm | 23 cm |
  | Awnings | 9 of 19 | 4.5 cm | 9.4 cm | 21 cm |
  | Ground floor, deck, canopy and stairs | 11 of 47 | too few to judge | | 15 cm |

  The other corners are behind leaves or dark on dark. An error of more than about 22 cm would also count as "not matched", so the table is a little kind to the model.
- **Inside:** about 190 of the room photos were matched in the same way and tied to the windows, which are measured from outside. The full floor plan is at the top of `rooms.py`. How far different photos disagree about the same thing:

  | Room | Walls | Furniture |
  | --- | --- | --- |
  | Living and dining | 3 cm, openings in the back wall 6 cm, washbasin niche 10 cm | 5 to 10 cm |
  | Bedroom one | 3 to 6 cm | 5 cm, the two round chairs 20 cm |
  | Bedroom two | 3 to 6 cm | 5 to 10 cm, stools 15 cm |
  | Bunk room | 12 cm towards the bathrooms | 5 to 10 cm |
  | Bedrooms three and four | 6 cm, short wall pieces 10 cm | 10 cm |
  | Sunken living room | about 3 cm, if the copper panels are standard 1.22 m sheets | 15 cm |

- **The land around the house:** the courtyard, lawn, walls and steps are measured like the house. Where the house or its outside stairs hide the lawn and the hillside in photo 0099, their colours come from the other drone photos that do see them.
- **Night:** one night photo from nearly the same direction was matched too. Its light is carried over to photo 0099, so every lamp outside is where it really is.

`cameras.json` holds the 80 camera positions in metres from the middle of the house. It says nothing about where on Earth the house stands.

## What is guesswork

- No photo shows the **kitchen**, so its cupboards and floor are plain guesses. So are two walls of the green bathroom.
- The fittings of the bathrooms are in the right order, but placed by eye in three of the five.
- The backs of furniture, the tops of wardrobes and the inside of walls are guesses.
- In the loft, the steel frames at the east end come from one photo and the others repeat their spacing. In the courtyard, one hanging bulb is measured and ten are placed by eye.
- The deck's stone base and its lower steps are behind trees in every photo.
- Where the house hides the hillside from every drone photo, the gaps are filled with pieces of the same slope from nearby. The ground under the back rooms is one such piece.
- Two people were retouched out of the drone photos. So were the parked trucks, a blue tin roof behind the house and the building rubble in the yard (`photos/kit.py`).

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

Three steps of the full chain need the survey's point cloud, which is too large for this repository: the empty hillside (`hillside_*.py`), the lawn under the outside stairs (`lawn.py`) and the night view (`night.py`). Their results are kept here as `hillside.webp`, `lawn.webp` and `night.webp`, so `finish.py` works without them.

| File | What it holds |
| --- | --- |
| `plan.py`, `roofgeo.py` | Measured levels, walls, openings and roof |
| `shell.py` | The outside: roof, loft, stairs, both floors, garden and their lamps |
| `rooms.py` | The rooms with their furniture and lamps |
| `parts.py`, `kit3d.py` | Shared pieces and Blender helpers |
| `people.py`, `folk.py` | The scale figures, 1.60 to 1.77 m tall, and where they stand |
| `shell_tex.py`, `rooms_tex.py`, `tex/` | Materials cut from the photos |
| `survey.py` | Measuring tools: where a point lands in a photo, and where a pixel is in the world |
| `clean.py`, `trees.py`, `hillside_*.py`, `lawn.py`, `night.py` | What the other photos add to photo 0099: no passers-by, trees in front of the house, the land behind it, the lamps at night |
| `merge.py`, `finish.py`, `pack.py` | Photo and model become one, and the web files with `prototypes/shared/kit.js` |
| `tone.py` | The calmer colours that the photo and every piece get at the very end |
