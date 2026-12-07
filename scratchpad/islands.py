import sys, re; sys.path.insert(0, "."); from geo_lib import *
gen = open(M + "/common/history/states/00_states.txt", encoding="utf-8-sig").read()
own = {}
for tag, provs in re.findall(r"country = c:(\w+)\s*owned_provinces = \{ ([^}]*) \}", gen):
    for p in provs.split(): own[p[1:].upper()] = tag
terr = {}
for l in open(G + "/map_data/province_terrains.txt", encoding="utf-8-sig"):
    m = re.match(r'\s*x([0-9A-Fa-f]{6})\s*=\s*"(\w+)"', l)
    if m: terr[m.group(1).upper()] = m.group(2)
for s in sys.argv[1:]:
    s = "STATE_" + s; seen = set()
    for p in sr[s]:
        if p in seen: continue
        comp, st = {p}, [p]
        while st:   # component across all states
            q = st.pop()
            for n in adj[q]:
                if n not in comp and own.get(n) == own.get(p) and n in st_of: comp.add(n); st.append(n)
        seen |= comp
        if len(comp) <= 3:
            print(s, own.get(p), ["x%s %s %s" % (c, cen[c], terr.get(c)) for c in comp], "nbrs", sorted(set(own.get(n) for c in comp for n in adj[c]) - {own.get(p), None}))
