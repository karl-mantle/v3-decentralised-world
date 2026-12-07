import re, os, collections
G = "C:/Program Files (x86)/Steam/steamapps/common/Victoria 3/game"
M = "C:/Users/Karl Mantle/Documents/Paradox Interactive/Victoria 3/mod/v3-decentralised-world"
st_of, sr, hubs, imp = {}, {}, {}, {}
for f in os.listdir(G + "/map_data/state_regions"):
    t = open(G + "/map_data/state_regions/" + f, encoding="utf-8-sig").read()
    for m in re.finditer(r"^(STATE_\w+)\s*=\s*\{(.*?)^\}", t, re.M | re.S):
        ps = [p.upper() for p in re.findall(r"x([0-9A-Fa-f]{6})", re.search(r"\bprovinces\s*=\s*\{([^}]*)\}", m.group(2)).group(1))]
        sr[m.group(1)] = ps
        for p in ps: st_of[p] = m.group(1)
        hubs[m.group(1)] = {k: h.upper() for k, h in re.findall(r'(city|port|farm|mine|wood)\s*=\s*"x([0-9A-Fa-f]{6})"', m.group(2))}
        i = re.search(r"\bimpassable\s*=\s*\{([^}]*)\}", m.group(2))
        imp[m.group(1)] = [p.upper() for p in re.findall(r"x([0-9A-Fa-f]{6})", i.group(1))] if i else []
cen = {l.split(",")[0][1:].upper(): tuple(map(int, l.split(",")[1:3])) for l in open(M + "/_tools/province_centroids.csv").read().split("\n")[1:] if l}
adj = collections.defaultdict(set)
for l in open(M + "/_tools/province_adjacency.csv").read().split("\n")[1:]:
    if l: a, b = l.split(","); adj[a[1:]].add(b[1:]); adj[b[1:]].add(a[1:])
dm = open(G + "/map_data/default.map", encoding="utf-8-sig").read()
sea = set(p.upper() for p in re.findall(r"x([0-9A-Fa-f]{6})", re.search(r"sea_starts\s*=\s*\{([^}]*)\}", dm).group(1)))
lakes = set(p.upper() for p in re.findall(r"x([0-9A-Fa-f]{6})", re.search(r"lakes\s*=\s*\{([^}]*)\}", dm).group(1)))
def coastal(p):  # touches a province that is in no state and is not a lake
    return any(q not in st_of and q not in lakes for q in adj[p])
v_owner = {}
vs = open(G + "/common/history/states/00_states.txt", encoding="utf-8-sig").read()
for tag, provs in re.findall(r"country\s*=\s*c:(\w+)\s*owned_provinces\s*=\s*\{([^}]*)\}", vs):
    for p in re.findall(r"x([0-9A-Fa-f]{6})", provs): v_owner[p.upper()] = tag
seas = set(re.findall(r"^(STATE_\w+)\s*=", open(G + "/map_data/state_regions/99_seas.txt", encoding="utf-8-sig").read(), re.M))
def coastal(p):
    return any(st_of.get(q) in seas for q in adj[p])
