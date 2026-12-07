import re, sys, os, collections, glob
game = sys.argv[1]
pops = collections.defaultdict(collections.Counter); owners = collections.defaultdict(list)
for f in glob.glob(os.path.join(game, "common/history/pops/*.txt")):
    txt = open(f, encoding="utf-8-sig").read()
    parts = re.split(r"\n\s*s:(STATE_\w+)\s*=\s*\{", txt)
    for i in range(1, len(parts), 2):
        for chunk in parts[i+1].split("create_pop")[1:]:
            cu = re.search(r"culture\s*=\s*(\w+)", chunk); sz = re.search(r"size\s*=\s*(\d+)", chunk)
            if cu and sz: pops[parts[i]][cu.group(1)] += int(sz.group(1))
for f in glob.glob(os.path.join(game, "common/history/states/*.txt")):
    txt = open(f, encoding="utf-8-sig").read()
    parts = re.split(r"\n\s*s:(STATE_\w+)\s*=\s*\{", txt)
    for i in range(1, len(parts), 2):
        for m in re.finditer(r"country\s*=\s*c:(\w+)\s*owned_provinces\s*=\s*\{([^}]*)\}", parts[i+1]):
            owners[parts[i]].append((m.group(1), m.group(2).split()))
sr = {}
for f in os.listdir(os.path.join(game, "map_data/state_regions")):
    t = open(os.path.join(game, "map_data/state_regions", f), encoding="utf-8-sig").read()
    for m in re.finditer(r"^(STATE_\w+)\s*=\s*\{(.*?)^\}", t, re.M | re.S):
        sr[m.group(1)] = re.findall(r"x([0-9A-Fa-f]{6})", re.search(r"provinces\s*=\s*\{([^}]*)\}", m.group(2)).group(1))
cen = {}
for line in open("_tools/province_centroids.csv").read().split("\n")[1:]:
    if line:
        p, x, y, n = line.split(","); cen[p[1:].upper()] = (int(x), int(y))
for s in []:
    s = "STATE_" + s
    pv = [cen[p.upper()] for p in sr[s]]
    xs = [p[0] for p in pv]; ys = [p[1] for p in pv]
    print(s, len(pv), "provs  x %d-%d y %d-%d" % (min(xs), max(xs), min(ys), max(ys)), "total", sum(pops[s].values()))
    print("   ", ", ".join("%s %d" % kv for kv in pops[s].most_common()))
    print("    owners 1836:", ", ".join("%s %d" % (t, len(p)) for t, p in owners[s]))
import collections
adj = collections.defaultdict(set)
for l in open("_tools/province_adjacency.csv").read().split("\n")[1:]:
    if l: a, b = l.split(","); adj[a[1:].upper()].add(b[1:].upper()); adj[b[1:].upper()].add(a[1:].upper())
st_of = {p.upper(): s for s, ps in sr.items() for p in ps}
for s in ["SOUTH_TYROL", "BUKOVINA", "DOBRUDJA"]:
    print(s, " ".join("x%s%s" % (p.upper(), cen[p.upper()]) for p in sr["STATE_" + s]))
b = [p.upper() for p in sr["STATE_BOHEMIA"]]
rim = []
for p in b:
    others = set(st_of.get(q) for q in adj[p]) - {"STATE_BOHEMIA", None}
    if others - {"STATE_MORAVIA"}:
        rim.append((p, sorted(o[6:] for o in others)))
print("BOHEMIA rim:", len(rim), "of", len(b))
for p, o in rim: print("  x%s %s %s" % (p, cen[p], o))
# south German pockets in eastern Europe
EMP = {"RUS", "POL", "UBD", "AUS", "HUN", "TRS", "CRO", "KRA"}
for s in sorted(pops):
    tot = sum(pops[s].values()); own = set(t for t, p in owners[s])
    if not tot or not own & EMP: continue
    sh = pops[s]["south_german"] / tot
    if sh >= 0.015 and pops[s].most_common(1)[0][0] != "south_german":
        print("SG %-24s %3d provs %.1f%% -> %d  owners %s" % (s[6:], len(sr[s]), 100 * sh, max(1, round(len(sr[s]) * sh)), ",".join(sorted(own))))
