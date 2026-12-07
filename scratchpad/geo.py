import re, os, sys, json
import numpy as np
game = "C:/Program Files (x86)/Steam/steamapps/common/Victoria 3/game"
mod = "C:/Users/Karl Mantle/Documents/Paradox Interactive/Victoria 3/mod/v3-decentralised-world"
B = {  # lon_min, lon_max, lat_min, lat_max
"COLORADO":(-109.05,-102.05,37,41),"WYOMING":(-111.05,-104.05,41,45),"UTAH":(-114.05,-109.05,37,42),
"KANSAS":(-102.05,-94.6,37,40),"NEBRASKA":(-104.05,-95.3,40,43),"NORTH_DAKOTA":(-104.05,-96.55,45.93,49),
"SOUTH_DAKOTA":(-104.05,-96.44,42.5,45.94),"MONTANA":(-116.05,-104.04,44.36,49),"WASHINGTON":(-124.7,-116.9,45.55,49),
"OREGON":(-124.5,-116.46,42,46.3),"IDAHO":(-117.24,-111.04,42,49),"NEVADA":(-120,-114.04,35,42),
"ARIZONA":(-114.8,-109.05,31.33,37),"NEW_MEXICO":(-109.05,-103,31.33,37),"TEXAS":(-106.6,-93.5,25.84,36.5),
"OKLAHOMA":(-103,-94.43,33.6,37),"MINNESOTA":(-97.24,-89.5,43.5,49.38),"IOWA":(-96.64,-90.14,40.37,43.5),
"MISSOURI":(-95.77,-89.1,36,40.6),"ARKANSAS":(-94.62,-89.64,33,36.5),"LOUISIANA":(-94.04,-88.82,28.93,33.02),
"FLORIDA":(-87.63,-80.03,24.5,31),"GEORGIA":(-85.6,-80.84,30.36,35),"ALABAMA":(-88.47,-84.89,30.2,35),
"MISSISSIPPI":(-91.65,-88.1,30.17,35),"KENTUCKY":(-89.57,-81.96,36.5,39.15),"VIRGINIA":(-83.68,-75.24,36.54,39.47),
"NORTH_CAROLINA":(-84.32,-75.46,33.84,36.59),"SOUTH_CAROLINA":(-83.35,-78.54,32.03,35.22),
"WISCONSIN":(-92.89,-86.8,42.49,47.08),"CALIFORNIA":(-124.4,-114.13,32.53,42),"TENNESSEE":(-90.31,-81.65,34.98,36.68)}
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
    pv = [cen[p] for p in sr["STATE_" + s] if p in cen]
    px = [p[0] for p in pv]; py = [p[1] for p in pv]
    lm, am = (a + b) / 2, (c + d) / 2
    X += [feats(a + .15, am), feats(b - .15, am)]; xs += [min(px), max(px)]
    Y += [feats(lm, c + .15), feats(lm, d - .15)]; ys += [max(py), min(py)]
cx = np.linalg.lstsq(np.array(X), np.array(xs), rcond=None)[0]
cy = np.linalg.lstsq(np.array(Y), np.array(ys), rcond=None)[0]
rx = np.array(X) @ cx - xs; ry = np.array(Y) @ cy - ys
print("resid x rms %.1f max %.1f  y rms %.1f max %.1f" % (np.sqrt((rx**2).mean()), abs(rx).max(), np.sqrt((ry**2).mean()), abs(ry).max()))
json.dump([list(cx), list(cy)], open(os.path.join(os.path.dirname(__file__), "geo.json"), "w"))
