"""Write _tools/province_centroids.csv: province id -> centre (x, y) in provinces.png pixels, and size.

The generator reads the CSV (stdlib only) to split states geographically. Rerun this only if
the game's map changes. Needs Pillow and numpy (the _tools/.venv Python has them):

    _tools/.venv/Scripts/python.exe _tools/province_centroids.py "<game folder>"
"""
import os, sys
import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
game = sys.argv[1]
img = np.asarray(Image.open(os.path.join(game, "map_data", "provinces.png")).convert("RGB"))
h, w, _ = img.shape
key = (img[..., 0].astype(np.int32) << 16) | (img[..., 1].astype(np.int32) << 8) | img[..., 2]
ids, inv = np.unique(key.ravel(), return_inverse=True)
n = np.bincount(inv)
xs = np.bincount(inv, weights=np.tile(np.arange(w), h)) / n
ys = np.bincount(inv, weights=np.repeat(np.arange(h), w)) / n
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "province_centroids.csv")
with open(out, "w", newline="\n") as f:
    f.write("province,x,y,pixels\n")
    for i, x, y, c in zip(ids, xs, ys, n):
        f.write("x%06X,%d,%d,%d\n" % (i, round(x), round(y), c))
print("%d provinces, map %dx%d -> %s" % (len(ids), w, h, out))
