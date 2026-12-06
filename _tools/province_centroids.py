"""Write _tools/province_centroids.csv (province id -> centre (x, y) in provinces.png pixels, and size)
and _tools/province_adjacency.csv (pairs of neighbouring provinces).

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

# neighbouring provinces (sharing a pixel edge) -> _tools/province_adjacency.csv
pairs = set()
for a, b in ((key[:, 1:], key[:, :-1]), (key[1:, :], key[:-1, :])):
    m = a != b
    lo, hi = np.minimum(a[m], b[m]), np.maximum(a[m], b[m])
    pairs |= set(zip(*np.unique(np.stack([lo, hi]), axis=1).tolist()))
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "province_adjacency.csv")
with open(out, "w", newline="\n") as f:
    f.write("a,b\n")
    for x, y in sorted(pairs):
        f.write("x%06X,x%06X\n" % (x, y))
print("%d adjacent pairs -> %s" % (len(pairs), out))

# neighbouring provinces whose centres are joined across a river -> _tools/province_rivers.csv
# (the generator makes those crossings dearer when it grows split-state sections)
riv = np.asarray(Image.open(os.path.join(game, "map_data", "rivers.png")).convert("RGB")).astype(np.int16)
river = ~((riv == 255).all(-1) | (riv == [122, 122, 122]).all(-1) | (riv == [255, 0, 128]).all(-1))
cx = dict(zip(ids.tolist(), xs)); cy = dict(zip(ids.tolist(), ys))
pa = np.array(sorted(pairs))
t = np.linspace(0.15, 0.85, 15)
px = (np.array([cx[a] for a in pa[:, 0]])[:, None] * (1 - t) + np.array([cx[b] for b in pa[:, 1]])[:, None] * t).round().astype(int) % w
py = (np.array([cy[a] for a in pa[:, 0]])[:, None] * (1 - t) + np.array([cy[b] for b in pa[:, 1]])[:, None] * t).round().astype(int).clip(0, h - 1)
crosses = river[py, px].any(1)
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "province_rivers.csv")
with open(out, "w", newline="\n") as f:
    f.write("a,b\n")
    for (a, b) in pa[crosses]:
        f.write("x%06X,x%06X\n" % (a, b))
print("%d river crossings -> %s" % (crosses.sum(), out))
