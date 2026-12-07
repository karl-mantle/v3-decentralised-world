import sys; sys.path.insert(0, "."); from geo_lib import *
import re
terr = {}
for l in open(G + "/map_data/province_terrains.txt", encoding="utf-8-sig"):
    m = re.match(r'\s*x([0-9A-Fa-f]{6})\s*=\s*"(\w+)"', l)
    if m: terr[m.group(1).upper()] = m.group(2)
for s in sys.argv[1:]:
    s = "STATE_" + s
    print(s)
    for p in sorted(sr[s], key=lambda p: (v_owner.get(p, ""), cen[p][1])):
        print("  %s %-4s %s %s%s" % (p, v_owner.get(p, "-"), cen[p], terr.get(p, "?")[:6], " coast" if coastal(p) else ""))
