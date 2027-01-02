# The website's pictures

Every picture on the home, booking and Weekend Kit pages was chosen from 858 originals and finished here, so that they look like one set: soft warm whites, brown instead of red timber, olive greens, lamplight without the yellow cast. Small distractions are taken out, such as switches, sockets, stickers, a garden hose and parked trucks. Nothing is added, and no room is made larger or given things it doesn't have.

`recipes.py` is the list. Each line names a picture, the photographer's number of its original, how it is cropped, what is taken out and how its colours are set. To change a picture, change its line and make it again.

## Make them again

The originals are not in this repository. Put them in `originals/edited`, `originals/raw` and `originals/helicam`. Git ignores them, and the working copies too.

```bash
cd photos
python3.12 -m venv venv
venv/bin/pip install "torch==2.5.*" opencv-python-headless scipy pillow "numpy<2.3"
curl -LO https://github.com/enesmsahin/simple-lama-inpainting/releases/download/v0.1.0/big-lama.pt
venv/bin/python make.py work
venv/bin/python make.py clean
venv/bin/python make.py look
venv/bin/python make.py web
```

Add names to work on a few pictures only: `venv/bin/python make.py look bed1-hills pool-still`.

`big-lama.pt` is the [LaMa](https://github.com/advimman/lama) model, which fills in what stood behind a thing that is taken out. It is a 200 MB download and not part of this repository.

`kit.py` clears the yard behind the house in the Weekend Kit's drone photo. The kit's colours are set in `model/tone.py`.
