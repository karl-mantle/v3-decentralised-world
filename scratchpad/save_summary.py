"""Summarise land ownership in a Victoria 3 plain-text save: tag -> [states, provinces, regions]."""
import re, sys, collections, json

SEC = re.compile(r"^([a-z_]+)=\{\s*$")
ENTRY = re.compile(r"^(\d+)=\{\s*$")
prov_state, countries, states = {}, {}, {}
section, cur, cur_prov = None, None, None
with open(sys.argv[1], encoding="utf-8", errors="ignore") as f:
    for line in f:
        m = SEC.match(line)
        if m:
            section, cur = m.group(1), None
            continue
        if section == "provinces":
            if line.startswith("\t") and not line.startswith("\t\t") and line.rstrip().endswith("={"):
                cur_prov = int(line.strip()[:-2])
            elif line.startswith("\t\tstate="):
                prov_state[cur_prov] = int(line.split("=")[1])
        elif section in ("country_manager", "states"):
            m = ENTRY.match(line)
            if m:
                cur = int(m.group(1))
                continue
            if cur is None or not line.startswith("\t") or line.startswith("\t\t"):
                continue
            k, _, v = line.strip().partition("=")
            if section == "country_manager":
                if k == "definition":
                    countries[cur] = v.strip('"')
                elif k == "country_type":
                    pass
            else:
                st = states.setdefault(cur, {})
                if k in ("country", "region", "incorporation"):
                    st[k] = v.strip('"')
        elif section == "date" or line.startswith("date="):
            pass

nprov = collections.Counter(prov_state.values())
own = collections.defaultdict(lambda: [0, 0, []])
for sid, st in states.items():
    if "country" not in st or "region" not in st:
        continue
    tag = countries.get(int(st["country"]), "?" + st["country"])
    own[tag][0] += 1
    own[tag][1] += nprov[sid]
    own[tag][2].append(st["region"])
json.dump(own, open(sys.argv[2], "w"))
print("provinces", len(prov_state), "countries", len(countries), "states", len(states), "landowners", len(own))
