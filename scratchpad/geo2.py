import re, os, sys, json
import numpy as np
game = "C:/Program Files (x86)/Steam/steamapps/common/Victoria 3/game"
mod = "C:/Users/Karl Mantle/Documents/Paradox Interactive/Victoria 3/mod/v3-decentralised-world"
B = {
"TEXAS":(-106.6,-93.5,25.84,36.5),"FLORIDA":(-87.63,-80.03,24.5,31),"LOUISIANA":(-94.04,-88.82,28.93,33.02),
"ARIZONA":(-114.8,-109.05,31.33,37),"NEW_MEXICO":(-109.05,-103,31.33,37),
"BAJA_CALIFORNIA":(-117.1,-109.4,22.9,32.7),"YUCATAN":(-92.5,-86.7,17.8,21.6),"HONDURAS":(-89.35,-83.15,12.98,16.5),
"NICARAGUA":(-87.7,-83.1,10.7,15.0),"COSTA_RICA":(-85.95,-82.55,8.0,11.2),"PANAMA":(-83.05,-77.15,7.2,9.65),
"WESTERN_CUBA+CENTRAL_CUBA+EASTERN_CUBA":(-84.95,-74.13,19.82,23.2),"JAMAICA":(-78.37,-76.18,17.7,18.52),
"GUATEMALA":(-92.23,-87.68,13.15,18.5)}
def text(p): return open(p, encoding="utf-8-sig").read()
sr = {}
for f in os.listdir(os.path.join(game, "map_data/state_regions")):
    for m in re.finditer(r"^(STATE_\w+)\s*=\s*\{(.*?)^\}", text(os.path.join(game, "map_data/state_regions", f)), re.M | re.S):
        sr[m.group(1)] = [x.upper() for x in re.findall(r"x([0-9A-Fa-f]{6})", re.search(r"provinces\s*=\s*\{([^}]*)\}", m.group(2)).group(1))]
cen = {}
for line in text(mod + "/_tools/province_centroids.csv").split("\n")[1:]:
    if line:
        p, x, y, n = line.split(","); cen[p[1:].upper()] = (int(x), int(y))
def feats(lo, la): return [1, lo, la, lo*lo, lo*la, la*la]
X, xs, Y, ys = [], [], [], []
for s, (a, b, c, d) in B.items():
    pv = [cen[p] for q in s.split("+") for p in sr["STATE_" + q] if p in cen]
    px = [p[0] for p in pv]; py = [p[1] for p in pv]
    lm, am = (a + b) / 2, (c + d) / 2
    X += [feats(a + .15, am), feats(b - .15, am)]; xs += [min(px), max(px)]
    Y += [feats(lm, c + .15), feats(lm, d - .15)]; ys += [max(py), min(py)]
cx = np.linalg.lstsq(np.array(X), np.array(xs), rcond=None)[0]
cy = np.linalg.lstsq(np.array(Y), np.array(ys), rcond=None)[0]
rx = np.array(X) @ cx - xs; ry = np.array(Y) @ cy - ys
print("resid x rms %.1f max %.1f  y rms %.1f max %.1f" % (np.sqrt((rx**2).mean()), abs(rx).max(), np.sqrt((ry**2).mean()), abs(ry).max()))
json.dump([list(cx), list(cy)], open(os.path.join(os.path.dirname(__file__), "geo_ca.json"), "w"))
