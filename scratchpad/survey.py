import re, sys, os, collections
game = sys.argv[1]
txt = open(os.path.join(game, "common/history/pops/05_north_america.txt"), encoding="utf-8-sig").read()
# split states at s:STATE_
parts = re.split(r"\n\s*s:(STATE_\w+)\s*=\s*\{", txt)
pops = {}
for i in range(1, len(parts), 2):
    s, body = parts[i], parts[i+1]
    c = collections.Counter()
    for m in re.finditer(r"create_pop\s*=\s*\{(.*?)\}", body, re.S):
        b = m.group(1)
        cu = re.search(r"culture\s*=\s*(\w+)", b); sz = re.search(r"size\s*=\s*(\d+)", b)
        if cu and sz: c[cu.group(1)] += int(sz.group(1))
    pops[s] = c
# provinces & hubs
sr = {}
for f in os.listdir(os.path.join(game, "map_data/state_regions")):
    t = open(os.path.join(game, "map_data/state_regions", f), encoding="utf-8-sig").read()
    for m in re.finditer(r"^(STATE_\w+)\s*=\s*\{(.*?)^\}", t, re.M | re.S):
        provs = re.findall(r"x([0-9A-Fa-f]{6})", re.search(r"provinces\s*=\s*\{([^}]*)\}", m.group(2)).group(1))
        sr[m.group(1)] = provs
cen = {}
for line in open("_tools/province_centroids.csv").read().split("\n")[1:]:
    if line:
        p, x, y, n = line.split(","); cen[p[1:].upper()] = (int(x), int(y))
for s in sys.argv[2:]:
    s = "STATE_" + s
    pv = [cen[p.upper()] for p in sr[s]]
    xs = [p[0] for p in pv]; ys = [p[1] for p in pv]
    tot = sum(pops.get(s, {}).values())
    print(s, len(pv), "provs  x %d-%d y %d-%d" % (min(xs), max(xs), min(ys), max(ys)), "total", tot)
    print("   ", ", ".join("%s %d" % kv for kv in pops.get(s, collections.Counter()).most_common()))
