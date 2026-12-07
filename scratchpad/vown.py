# map coloured by vanilla 1836 owner, owner tag labelled at each owner's provinces' mean; args: out STATES scale
import sys; sys.path.insert(0, "."); from geo_lib import *
import numpy as np
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS = None
states = sys.argv[2].split("+"); SC = int(sys.argv[3])
PAL = [(230,80,80),(80,160,230),(240,200,60),(120,200,120),(200,120,220),(250,150,60),(120,220,220),(170,120,80),(250,170,200),(150,150,150),(60,90,160),(200,220,90)]
ps = [p for s in states for p in sr[s]]; pset = set(ps)
tags = sorted(set(v_owner.get(p, "-") for p in ps)); col_of = {t: PAL[i % len(PAL)] for i, t in enumerate(tags)}
img = np.asarray(Image.open(G + "/map_data/provinces.png").convert("RGB"))
key = (img[..., 0].astype(np.int32) << 16) | (img[..., 1].astype(np.int32) << 8) | img[..., 2]
xs = [cen[p][0] for p in ps]; ys = [cen[p][1] for p in ps]
x0, y0, x1, y1 = min(xs)-15, min(ys)-15, max(xs)+15, max(ys)+15
k = key[y0:y1, x0:x1]; u, inv = np.unique(k, return_inverse=True)
col = np.array([col_of[v_owner.get("%06X" % v, "-")] if "%06X" % v in pset else (225,225,225) for v in u], np.uint8)
out = col[inv.reshape(k.shape)].copy()
for e, sl in (((k[1:] != k[:-1]), np.s_[1:, :]), ((k[:, 1:] != k[:, :-1]), np.s_[:, 1:])):
    part = out[sl]; part[e] = (part[e] * 0.75).astype(np.uint8)
stid = np.array([hash(st_of.get("%06X" % v, "")) for v in u])[inv.reshape(k.shape)]
for e, sl in (((stid[1:] != stid[:-1]), np.s_[1:, :]), ((stid[:, 1:] != stid[:, :-1]), np.s_[:, 1:])):
    out[sl][e] = 0
im = Image.fromarray(out).resize(((x1-x0)*SC, (y1-y0)*SC), Image.NEAREST); d = ImageDraw.Draw(im)
for gx in range((x0//25+1)*25, x1, 25): d.text(((gx-x0)*SC, 2), str(gx), fill=(0,0,0))
for gy in range((y0//25+1)*25, y1, 25): d.text((2, (gy-y0)*SC), str(gy), fill=(0,0,0))
for s in states:
    for t in set(v_owner.get(p, "-") for p in sr[s]):
        pp = [p for p in sr[s] if v_owner.get(p, "-") == t]
        mx = sum(cen[p][0] for p in pp) / len(pp); my = sum(cen[p][1] for p in pp) / len(pp)
        d.text(((mx-x0)*SC-8, (my-y0)*SC-5), t, fill=(0,0,0))
    for t, h in hubs[s].items():
        x, y = cen[h]; d.ellipse([(x-x0)*SC-3, (y-y0)*SC-3, (x-x0)*SC+3, (y-y0)*SC+3], fill=(0,0,0))
im.save(sys.argv[1]); print(sys.argv[1], im.size)
