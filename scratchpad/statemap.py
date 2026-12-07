"""Colour provinces by state region, label states and hubs. args: game out x0 y0 x1 y1 [scale]"""
import os, re, sys, colorsys
import numpy as np
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS = None
game, out = sys.argv[1], sys.argv[2]
x0, y0, x1, y1 = map(int, sys.argv[3:7]); SC = int(sys.argv[7]) if len(sys.argv) > 7 else 3
st, hubs = {}, {}
for f in os.listdir(game + "/map_data/state_regions"):
    t = open(game + "/map_data/state_regions/" + f, encoding="utf-8-sig").read()
    for m in re.finditer(r"^(STATE_\w+)\s*=\s*\{(.*?)^\}", t, re.M | re.S):
        for p in re.findall(r"x([0-9A-Fa-f]{6})", re.search(r"provinces\s*=\s*\{([^}]*)\}", m.group(2)).group(1)):
            st[int(p, 16)] = m.group(1)
        hubs[m.group(1)] = [int(h, 16) for h in re.findall(r'(?:city|port|farm|mine|wood)\s*=\s*"x([0-9A-Fa-f]{6})"', m.group(2))]
img = np.asarray(Image.open(game + "/map_data/provinces.png").convert("RGB"))[y0:y1, x0:x1]
key = (img[..., 0].astype(np.int32) << 16) | (img[..., 1].astype(np.int32) << 8) | img[..., 2]
u, inv = np.unique(key, return_inverse=True)
names = sorted(set(st.get(k) for k in u if k in st))
pal = {n: tuple(int(255 * c) for c in colorsys.hsv_to_rgb((i * 0.618) % 1, 0.45, 0.92)) for i, n in enumerate(names)}
col = np.array([pal[st[k]] if k in st else (140, 175, 215) for k in u], np.uint8)
o = col[inv.reshape(key.shape)]
for sl, e in ((np.s_[1:, :], key[1:, :] != key[:-1, :]), (np.s_[:, 1:], key[:, 1:] != key[:, :-1])):
    part = o[sl]; part[e] = (part[e] * 0.8).astype(np.uint8)
sk = np.vectorize(lambda k: hash(st.get(k, "")))(key)
for sl, e in ((np.s_[1:, :], sk[1:, :] != sk[:-1, :]), (np.s_[:, 1:], sk[:, 1:] != sk[:, :-1])):
    part = o[sl]; part[e] = 0
riv = np.asarray(Image.open(game + "/map_data/rivers.png").convert("RGB"))[y0:y1, x0:x1].astype(int)
rm = ~(((riv == 255).all(-1)) | ((riv == [122, 122, 122]).all(-1)) | ((riv == [255, 0, 128]).all(-1)))
o[rm] = (30, 60, 200)
im = Image.fromarray(o).resize(((x1 - x0) * SC, (y1 - y0) * SC), Image.NEAREST)
d = ImageDraw.Draw(im)
for g in range((x0 // 25 + 1) * 25, x1, 25):
    d.line([((g - x0) * SC, 0), ((g - x0) * SC, 8 if g % 50 else 14)], fill=0); d.text(((g - x0) * SC + 2, 2), str(g), fill=0) if g % 50 == 0 else None
for g in range((y0 // 25 + 1) * 25, y1, 25):
    d.line([(0, (g - y0) * SC), (8 if g % 50 else 14, (g - y0) * SC)], fill=0); d.text((2, (g - y0) * SC + 2), str(g), fill=0) if g % 50 == 0 else None
cen = {}
for l in open("C:/Users/Karl Mantle/Documents/Paradox Interactive/Victoria 3/mod/v3-decentralised-world/_tools/province_centroids.csv").read().split("\n")[1:]:
    if l: p, x, y, _ = l.split(","); cen[int(p[1:], 16)] = (int(x), int(y))
for n in names:
    pts = [cen[k] for k in u if st.get(k) == n]
    mx, my = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    d.text(((mx - x0) * SC - 20, (my - y0) * SC), n[6:], fill=(0, 0, 0))
    for h in hubs[n]:
        if h in cen and x0 <= cen[h][0] < x1 and y0 <= cen[h][1] < y1:
            px, py = (cen[h][0] - x0) * SC, (cen[h][1] - y0) * SC
            d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(0, 0, 0))
im.save(out)
