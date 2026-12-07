import sys, re; sys.path.insert(0, "."); from geo_lib import *
gen = open(M + "/common/history/states/00_states.txt", encoding="utf-8-sig").read()
own = {}
for tag, provs in re.findall(r"country = c:(\w+)\s*owned_provinces = \{ ([^}]*) \}", gen):
    for p in provs.split(): own[p[1:].upper()] = tag
for s in sys.argv[1:]:
    s = "STATE_" + s
    print(s, {t: (h, cen[h], own.get(h), "coast" if coastal(h) else "") for t, h in hubs[s].items()})
    print("  coastal:", sorted((cen[p][1], p, own.get(p)) for p in sr[s] if coastal(p)))
