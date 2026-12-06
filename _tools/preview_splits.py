"""Render every state in state_splits.py, coloured by owner, from the generated mod files.

Writes _previews/<STATE>.png (git-ignored). Section anchors are drawn as white rings, hubs as
black dots, water in blue, and provinces.png coordinates are marked every 50 px, so anchors can
be read off the image. Any state can be named on the command line, split or not; join states
with + to draw them in one image (e.g. STATE_GEORGIA+STATE_ALABAMA).
Needs Pillow and numpy (the _tools/.venv Python has them):

    _tools/.venv/Scripts/python.exe _tools/preview_splits.py "<game folder>" [STATE_X ...]
"""
import os, re, sys
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from state_splits import STATE_SPLITS   # noqa: E402

Image.MAX_IMAGE_PIXELS = None
SCALE, MARGIN = 2, 40
game = sys.argv[1]
mod = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
wanted = sys.argv[2:] or list(STATE_SPLITS)


def text(p):
    with open(p, encoding="utf-8-sig") as f:
        return f.read()


defs = {}   # tag -> (culture, rgb)
for m in re.finditer(r"^(\w+) = \{\s*color = \{ (\d+) (\d+) (\d+) \}.*?cultures = \{ (\w+) \}",
                     text(os.path.join(mod, "common/country_definitions/zz_dw_ds_countries.txt")), re.M | re.S):
    defs[m.group(1)] = (m.group(5), tuple(int(v) for v in m.group(2, 3, 4)))
names = dict(re.findall(r'^ (\w+): "(.*)"', text(os.path.join(mod, "localization/english/dw_l_english.yml")), re.M))
states_txt = text(os.path.join(mod, "common/history/states/00_states.txt"))
land, hubs = set(), {}
for f in os.listdir(os.path.join(game, "map_data", "state_regions")):
    for m in re.finditer(r"^(STATE_\w+)\s*=\s*\{(.*?)^\}", text(os.path.join(game, "map_data", "state_regions", f)), re.M | re.S):
        land |= set(int(x, 16) for x in re.findall(r"x([0-9A-Fa-f]{6})", re.search(r"provinces\s*=\s*\{([^}]*)\}", m.group(2)).group(1)))
        hubs[m.group(1)] = [int(x, 16) for x in re.findall(r'(?:city|port|farm|mine|wood)\s*=\s*"x([0-9A-Fa-f]{6})"', m.group(2))]
cen = {}
for line in text(os.path.join(mod, "_tools", "province_centroids.csv")).split("\n")[1:]:
    if line:
        pid, x, y, _n = line.split(",")
        cen[int(pid[1:], 16)] = (int(x), int(y))

img = np.asarray(Image.open(os.path.join(game, "map_data", "provinces.png")).convert("RGB"))
key_all = (img[..., 0].astype(np.int32) << 16) | (img[..., 1].astype(np.int32) << 8) | img[..., 2]
os.makedirs(os.path.join(mod, "_previews"), exist_ok=True)

for arg in wanted:
    group = arg.split("+")
    owner = {}
    for s in group:
        blk = re.search(r"s:%s = \{(.*?)\n\t\}" % s, states_txt, re.S).group(1)
        for tag, provs in re.findall(r"country = c:(\w+)\s*owned_provinces = \{ ([^}]*) \}", blk):
            for p in provs.split():
                owner[int(p[1:], 16)] = tag
    ys, xs = np.nonzero(np.isin(key_all, list(owner)))
    x0, y0 = max(xs.min() - MARGIN, 0), max(ys.min() - MARGIN, 0)
    x1, y1 = xs.max() + MARGIN, ys.max() + MARGIN
    key = key_all[y0:y1, x0:x1]
    u, inv = np.unique(key, return_inverse=True)
    col = np.array([defs.get(owner.get(k), (None, (90, 90, 90)))[1] if k in owner else
                    ((215, 215, 205) if k in land else (140, 175, 215)) for k in u], np.uint8)
    out = col[inv.reshape(key.shape)]
    for edge, sl in (((key[1:, :] != key[:-1, :]), np.s_[1:, :]), ((key[:, 1:] != key[:, :-1]), np.s_[:, 1:])):
        part = out[sl]
        part[edge] = (part[edge] * 0.7).astype(np.uint8)
    im = Image.fromarray(out).resize(((x1 - x0) * SCALE, (y1 - y0) * SCALE), Image.NEAREST)
    d = ImageDraw.Draw(im)
    for gx in range((x0 // 50 + 1) * 50, x1, 50):
        d.line([((gx - x0) * SCALE, 0), ((gx - x0) * SCALE, 6)], fill=(0, 0, 0))
        d.text(((gx - x0) * SCALE + 2, 2), str(gx), fill=(0, 0, 0))
    for gy in range((y0 // 50 + 1) * 50, y1, 50):
        d.line([(0, (gy - y0) * SCALE), (6, (gy - y0) * SCALE)], fill=(0, 0, 0))
        d.text((2, (gy - y0) * SCALE + 2), str(gy), fill=(0, 0, 0))
    for s in group:
        for c, v in STATE_SPLITS.get(s, {}).get("sections", {}).items():
            pts = (v.get("anchors", []) + [a[:2] for a in v.get("pocket", [])]) if isinstance(v, dict) else v
            for ax, ay in pts:
                px, py = (ax - x0) * SCALE, (ay - y0) * SCALE
                d.ellipse([px - 4, py - 4, px + 4, py + 4], outline=(255, 255, 255), width=2)
        for h in hubs.get(s, []):
            px, py = (cen[h][0] - x0) * SCALE, (cen[h][1] - y0) * SCALE
            d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(0, 0, 0))
    counts = {}
    for t in owner.values():
        counts[t] = counts.get(t, 0) + 1
    ly = im.size[1] - 16 * len(counts) - 4
    for t, n in sorted(counts.items(), key=lambda kv: -kv[1]):
        d.rectangle([4, ly, 16, ly + 12], fill=defs.get(t, (None, (90, 90, 90)))[1], outline=(0, 0, 0))
        d.text((20, ly), "%s %s (%d provinces)" % (t, names.get(t, ""), n), fill=(0, 0, 0))
        ly += 16
    name = group[0] if len(group) == 1 else "%s_to_%s" % (group[0], group[-1][6:])
    path = os.path.join(mod, "_previews", name + ".png")
    im.save(path)
    print(path)
