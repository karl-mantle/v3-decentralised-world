import sys, re, numpy as np
sys.path.insert(0, sys.argv[1]); from geo_lib import *
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS = None
states = sys.argv[3].split("+")
terr = {}
for l in open(G + "/map_data/province_terrains.txt", encoding="utf-8-sig"):
    m = re.match(r'\s*x([0-9A-Fa-f]{6})\s*=\s*"(\w+)"', l)
    if m: terr[m.group(1).upper()] = m.group(2)
C = {"plains": (200,220,140), "farmland": (170,210,110), "hills": (190,160,110), "mountain": (130,110,100), "jungle": (40,120,50),
     "forest": (80,150,80), "desert": (235,215,160), "savanna": (210,200,90), "wetland": (90,160,160), "tundra": (190,200,210), "snow": (250,250,250)}
img = np.asarray(Image.open(G + "/map_data/provinces.png").convert("RGB"))
key = (img[..., 0].astype(np.int32) << 16) | (img[..., 1].astype(np.int32) << 8) | img[..., 2]
ps = [p for s in states for p in sr[s]]
xs = [cen[p][0] for p in ps]; ys = [cen[p][1] for p in ps]
x0, y0, x1, y1 = min(xs)-40, min(ys)-40, max(xs)+40, max(ys)+40
k = key[y0:y1, x0:x1]; u, inv = np.unique(k, return_inverse=True)
pset = set(ps)
col = np.array([C.get(terr.get("%06X" % v), (255,0,255)) if "%06X" % v in pset else (225,225,225) for v in u], np.uint8)
out = col[inv.reshape(k.shape)]
stid = np.array([hash(st_of.get("%06X" % v, "")) for v in u])[inv.reshape(k.shape)]
for e, sl in (((stid[1:] != stid[:-1]), np.s_[1:, :]), ((stid[:, 1:] != stid[:, :-1]), np.s_[:, 1:])):
    out[sl][e] = 0
S = 3
im = Image.fromarray(out).resize(((x1-x0)*S, (y1-y0)*S), Image.NEAREST); d = ImageDraw.Draw(im)
for gx in range((x0//25+1)*25, x1, 25): d.text(((gx-x0)*S, 2), str(gx), fill=(0,0,0))
for gy in range((y0//25+1)*25, y1, 25): d.text((2, (gy-y0)*S), str(gy), fill=(0,0,0))
for s in states:
    for t, h in hubs[s].items():
        x, y = cen[h]; d.ellipse([(x-x0)*S-4, (y-y0)*S-4, (x-x0)*S+4, (y-y0)*S+4], fill=(255,0,0)); d.text(((x-x0)*S+5, (y-y0)*S-5), s[6:10]+" "+t, fill=(0,0,0))
im.save(sys.argv[2]); print(sys.argv[2])
