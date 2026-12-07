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
import json
EMP = {"RUS", "POL", "UBD", "AUS", "HUN", "TRS", "CRO", "KRA"}
SKIP = {"STATE_BURYATIA", "STATE_IRKUTSK", "STATE_TRANS_BAIKAL"}
hubs = {}
for f in os.listdir(os.path.join(game, "map_data/state_regions")):
    t = open(os.path.join(game, "map_data/state_regions", f), encoding="utf-8-sig").read()
    for m in re.finditer(r"^(STATE_\w+)\s*=\s*\{(.*?)^\}", t, re.M | re.S):
        hubs[m.group(1)] = dict((k, h.upper()) for k, h in re.findall(r'(city|port|farm|mine|wood)\s*=\s*"x([0-9A-Fa-f]{6})"', m.group(2)))
out = {}
for s in sorted(pops):
    tot = sum(pops[s].values())
    own = set(t for t, p in owners[s])
    if not tot or s in SKIP or not own & EMP:
        continue
    h = hubs[s]
    res = {"majority": pops[s].most_common(1)[0][0], "anchor": cen[h.get("city", next(iter(h.values())))], "provs": len(sr[s])}
    used = set()
    for cul, order in (("ashkenazi", ["farm", "wood", "mine", "port", "city"]), ("east_german", ["wood", "mine", "farm", "port", "city"])):
        share = pops[s][cul] / tot
        if share >= 0.015:
            k = next((k for k in order if k in h and h[k] not in used), None) or next(k for k in order if k in h)
            used.add(h[k])
            res[cul] = (cen[h[k]][0], cen[h[k]][1], max(1, round(len(sr[s]) * share)), k, round(100 * share, 1))
    if len(res) > 3:
        out[s] = res
for s, r in out.items():
    print(s, r)
json.dump(out, open(os.path.join(os.path.dirname(__file__), "pockets.json"), "w"))
