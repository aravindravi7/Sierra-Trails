# The toy villa

The 3D model behind `prototypes/kit.html`. It is built in code with Blender as a Python module, so there is no Blender file and nothing to install besides Python 3.13 and five packages.

```bash
cd model
python3.13 -m venv venv
venv/bin/pip install bpy==5.3.1 numpy==2.6.0 scipy==1.18.1 OpenEXR==3.5.5 pillow==13.0.0
./render.sh
venv/bin/python export.py
```

`render.sh` needs about 45 minutes on four processor cores and skips pictures that already exist. `export.py` then writes the web versions to `prototypes/media`.

| File | What it holds |
| --- | --- |
| `build.py` | Colours, sizes, light and movement, all near the top, and the commands |
| `house.py`, `furniture.py` | The villa, floor by floor, and what is in the rooms |
| `garden.py` | The hill, pool, trees, stream and campfire |
| `figures.py` | The people, the dog and the Pajero |
| `kit.py`, `post.py` | Shared shapes and the finishing of each picture |

After changing the model or the movement, delete `model/out` and `model/work` before rendering again.

## Drawn from photographs, not measured

The roof, balconies, windows and room layout follow the photos and the owner's room plan. These parts are guesses, for want of photos: the kitchen, the inside of the loft, the bathrooms, where the campfire is, where the stream runs, the rows of tea bushes, and how high the pool sits above the yard.
