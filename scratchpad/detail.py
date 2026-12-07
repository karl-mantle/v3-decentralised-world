# owner-coloured map with each province's terrain letter, 1836 owner and id suffix
import sys, re, numpy as np
sys.path.insert(0, sys.argv[1]); from geo_lib import *
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS = None
states = sys.argv[3].split("+"); SC = int(sys.argv[4]) if len(sys.argv) > 4 else 4
terr = {}
for l in open(G + "/map_data/province_terrains.txt", encoding="utf-8-sig"):
    m = re.match(r'\s*x([0-9A-Fa-f]{6})\s*=\s*"(\w+)"', l)
    if m: terr[m.group(1).upper()] = m.group(2)
gen = open(M + "/common/history/states/00_states.txt", encoding="utf-8-sig").read()
own = {}
for tag, provs in re.findall(r"country = c:(\w+)\s*owned_provinces = \{ ([^}]*) \}", gen):
    for p in provs.split(): own[p[1:].upper()] = tag
defs = {m.group(1): tuple(int(v) for v in m.group(2, 3, 4)) for m in re.finditer(r"^(\w+) = \{\s*color = \{ (\d+) (\d+) (\d+) \}", open(M + "/common/country_definitions/zz_dw_ds_countries.txt", encoding="utf-8-sig").read(), re.M)}
PAL = [(230,80,80),(80,160,230),(240,200,60),(120,200,120),(200,120,220),(250,150,60),(120,220,220),(170,120,80),(250,170,200),(150,150,150)]
if len(sys.argv) > 5:
    tags = sorted(set(own.get(p) for s in states for p in sr[s]), key=str)
    defs = dict(defs); defs.update({t: PAL[i % len(PAL)] for i, t in enumerate(tags)})
img = np.asarray(Image.open(G + "/map_data/provinces.png").convert("RGB"))
key = (img[..., 0].astype(np.int32) << 16) | (img[..., 1].astype(np.int32) << 8) | img[..., 2]
ps = [p for s in states for p in sr[s]]; pset = set(ps)
xs = [cen[p][0] for p in ps]; ys = [cen[p][1] for p in ps]
x0, y0, x1, y1 = min(xs)-15, min(ys)-15, max(xs)+15, max(ys)+15
k = key[y0:y1, x0:x1]; u, inv = np.unique(k, return_inverse=True)
col = np.array([defs.get(own.get("%06X" % v), (90,90,90)) if "%06X" % v in pset else (225,225,225) for v in u], np.uint8)
out = col[inv.reshape(k.shape)].copy()
for e, sl in (((k[1:] != k[:-1]), np.s_[1:, :]), ((k[:, 1:] != k[:, :-1]), np.s_[:, 1:])):
    part = out[sl]; part[e] = (part[e] * 0.6).astype(np.uint8)
stid = np.array([hash(st_of.get("%06X" % v, "")) for v in u])[inv.reshape(k.shape)]
for e, sl in (((stid[1:] != stid[:-1]), np.s_[1:, :]), ((stid[:, 1:] != stid[:, :-1]), np.s_[:, 1:])):
    out[sl][e] = 0
im = Image.fromarray(out).resize(((x1-x0)*SC, (y1-y0)*SC), Image.NEAREST).convert("RGB"); d = ImageDraw.Draw(im)
STEP = 10 if SC >= 3 else 50
for gx in range((x0//STEP+1)*STEP, x1, STEP): d.text(((gx-x0)*SC, 2), str(gx), fill=(0,0,0))
for gy in range((y0//STEP+1)*STEP, y1, STEP): d.text((2, (gy-y0)*SC), str(gy), fill=(0,0,0))
hubset = {h: t for s in states for t, h in hubs[s].items()}
for p in (ps if SC >= 3 else [h for h in ps if h in hubset]):
    x, y = cen[p]; t = terr.get(p, "?")[:2]
    lab = t + ("*" if p in hubset else "") + "\n" + v_owner.get(p, "")[:3] + "\n" + p[-3:]
    d.multiline_text(((x-x0)*SC-8, (y-y0)*SC-14), lab, fill=(255,0,0) if p in hubset else (0,0,0), spacing=0)
names = dict(re.findall(r'^ (\w+): "(.*)"', open(M + "/localization/english/dw_l_english.yml", encoding="utf-8-sig").read(), re.M))
ly = 20
for t in sorted(set(own.get(p) for p in ps)):
    d.rectangle([im.size[0]-180, ly, im.size[0]-168, ly+12], fill=defs.get(t, (90,90,90))); d.text((im.size[0]-164, ly), names.get(t, t), fill=(0,0,0)); ly += 16
im.save(sys.argv[2]); print(sys.argv[2], im.size)
