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
hubs = {}
for f in os.listdir(os.path.join(game, "map_data/state_regions")):
    t = open(os.path.join(game, "map_data/state_regions", f), encoding="utf-8-sig").read()
    for m in re.finditer(r"^(STATE_\w+)\s*=\s*\{(.*?)^\}", t, re.M | re.S):
        hubs[m.group(1)] = dict((k, h.upper()) for k, h in re.findall(r'(city|port|farm|mine|wood)\s*=\s*"x([0-9A-Fa-f]{6})"', m.group(2)))
pk = json.load(open(os.path.join(os.path.dirname(__file__), "pockets.json")))
def anchor(s):
    h = hubs[s]; p = h.get("city") or next(iter(h.values())); return cen[p]
def maj(s): return pops[s].most_common(1)[0][0]

p = "_tools/state_splits.py"
t = open(p, encoding="utf-8").read()

# Bukovina: replace the pocket-only entry
i = t.index('    "STATE_BUKOVINA": {'); j = t.index("\n    },\n", i) + len("\n    },\n")
t = t[:i] + '''    "STATE_BUKOVINA": {
        "sections": {
            "ukrainian": {"provinces": ["x7E6263", "x31A0A0", "x067DF0"]},           # Czernowitz and the north
            "romanian": {"provinces": ["x00A7F4", "xFFCCDA"]},                       # Suceava and the south
        },
        "pops": {
            "polish": ["ukrainian"], "ashkenazi": ["ukrainian"],
            "south_german": ["romanian"], "szekely": ["romanian"], "hungarian": ["romanian"],
        },
    },
''' + t[j:]
# Banat: the Danube Swabians get a pocket instead of going to the Hungarians
a = '''            "south_german": ["hungarian"],      # the Danube Swabians\n'''
assert t.count(a) == 1; t = t.replace(a, "")

# South German pockets in eastern Europe
SG = {"STATE_BANAT": 2, "STATE_BEKES": 1, "STATE_CENTRAL_HUNGARY": 2, "STATE_CROATIA": 1, "STATE_DELVIDEK": 2,
      "STATE_MORAVIA": 2, "STATE_NORTHERN_TRANSYLVANIA": 2, "STATE_SLAVONIA": 1, "STATE_SLOVAKIA": 2,
      "STATE_SLOVENIA": 1, "STATE_SOUTHERN_TRANSYLVANIA": 1, "STATE_TRANSDANUBIA": 3}
new = []
for s, n in SG.items():
    used = set()
    for c in ("ashkenazi", "east_german"):
        if c in pk.get(s, {}):
            used.add(tuple(pk[s][c][:2]))
    h = hubs[s]
    k = next((k for k in ["mine", "wood", "farm", "port", "city"] if k in h and cen[h[k]] not in used), "city")
    x, y = cen[h[k]]
    line = '            "south_german": {"pocket": [(%d, %d, %d)]},\n' % (x, y, n)
    key = '    "%s": {\n        "sections": {\n' % s
    if key in t:
        t = t.replace(key, key + line, 1)
    else:
        new.append('    "%s": {\n        "sections": {\n%s            "%s": [(%d, %d)],\n        },\n    },\n' % ((s, line) + (maj(s),) + anchor(s)))

def pocket_entry(s, x, y, n, comment=""):
    return '    "%s": {%s\n        "sections": {\n            "bedouin": {"pocket": [(%d, %d, %d)]},\n            "%s": [(%d, %d)],\n        },\n    },\n' % ((s, comment, x, y, n, maj(s)) + anchor(s))
nc = max((cen[q.upper()] for q in sr["STATE_NORTH_CAMEROON"]), key=lambda c: -c[1])

add = '''
    # ---------------------------------------------------------------- North Africa
    "STATE_MARRAKECH": {
        "sections": {
            "berber": [(3954, 1348), (3960, 1365), (3945, 1375), (3925, 1380)],      # the High Atlas and the Sous
            "maghrebi": [(3889, 1336), (3916, 1339), (3921, 1319), (3900, 1355)],
        },
        "pops": {
            "bambara": ["maghrebi"], "sephardic": ["maghrebi"],
        },
    },
    "STATE_FEZ": {
        "sections": {
            "berber": {"pocket": [(3980, 1315, 2)]},                                  # the Middle Atlas
            "maghrebi": [(3960, 1290)],
        },
    },
    "STATE_AL_RIF": {
        "sections": {
            "berber": {"pocket": [(4005, 1265, 1)]},                                  # the Rif mountains
            "maghrebi": [(3970, 1262)],
        },
    },
    "STATE_ORAN": {
        "sections": {
            "berber": {"pocket": [(4058, 1285, 3)]},                                  # the Tlemcen and Trara hills
            "maghrebi": [(4090, 1280)],
        },
    },
    "STATE_ALGIERS": {
        "sections": {
            "berber": [(4175, 1240), (4190, 1250), (4185, 1265), (4168, 1271), (4195, 1235)],   # Kabylie
            "maghrebi": [(4130, 1240), (4145, 1235), (4130, 1270), (4145, 1295), (4160, 1310)],  # Algiers, the Mitidja, Titteri
        },
    },
    "STATE_CONSTANTINE": {
        "sections": {
            "maghrebi": {"pocket": [(4280, 1250, 5)]},                                # Bone and the coast
            "berber": [(4230, 1260)],
        },
    },
    "STATE_TUNISIA": {
        "sections": {
            "berber": {"pocket": [(4320, 1365, 3)]},                                  # Djerba and the Matmata
            "maghrebi": [(4310, 1260)],
        },
    },
    "STATE_TRIPOLI": {
        "sections": {
            "berber": {"pocket": [(4360, 1360, 5)]},                                  # the Jebel Nafusa
            "maghrebi": [(4397, 1334), (4370, 1335), (4420, 1340), (4345, 1340)],    # Tripoli and the coast
            "bedouin": [(4450, 1380), (4500, 1400), (4400, 1400), (4476, 1379), (4320, 1396)],
        },
    },
    "STATE_MATRUH": {
        "sections": {
            "berber": {"pocket": [(4692, 1425, 3)]},                                  # Siwa
            "misri": [(4729, 1376), (4760, 1385), (4775, 1400), (4750, 1420)],       # towards Alexandria
            "bedouin": [(4667, 1369), (4695, 1366), (4710, 1367), (4700, 1400), (4730, 1450), (4760, 1460)],
        },
    },
    "STATE_SINAI": {
        "sections": {
            "misri": [(4860, 1410)],
        },
    },
    # Bedouin pockets in the Sahara and the Sahel, sized by their share of the pops
'''
for s, x, y, n, c in [("STATE_INNER_MOROCCO", 4050, 1400, 3, ""), ("STATE_SAHARA", 4170, 1380, 30, "    # the Chaamba"),
                      ("STATE_EAST_SAHARA", 4300, 1430, 23, ""), ("STATE_EGYPTIAN_DESERT", 4700, 1480, 29, ""),
                      ("STATE_UPPER_EGYPT", 4895, 1570, 2, "    # the eastern desert"),
                      ("STATE_CHAD", 4560, 1740, 51, "    # the Baggara and Shuwa Arabs"), ("STATE_WADDAI", 4680, 1810, 6, ""),
                      ("STATE_DARFUR", 4680, 1870, 3, ""), ("STATE_ERITREA", 4950, 1700, 2, "    # the Rashaida"),
                      ("STATE_NORTH_CAMEROON", nc[0], nc[1], 1, "    # by Lake Chad")]:
    add += pocket_entry(s, x, y, n, c)
add += '''
    # ---------------------------------------------------------------- Sudan
    "STATE_DONGOLA": {
        "sections": {
            "sudanese": [(4814, 1610), (4790, 1640), (4776, 1649), (4800, 1680), (4830, 1700), (4860, 1694),
                         (4850, 1720)],                                               # the Nile valley
            "beja": [(4904, 1667), (4939, 1650), (4920, 1700), (4950, 1620), (4900, 1620)],   # the Red Sea hills
            "bedouin": [(4700, 1620), (4700, 1680), (4740, 1600), (4740, 1700), (4680, 1650)],  # the desert
        },
    },
    "STATE_KORDOFAN": {
        "sections": {
            "sudanese": [(4740, 1760), (4790, 1760), (4740, 1814), (4785, 1813)],     # El Obeid and the north
            "nuba": [(4767, 1845), (4740, 1850), (4800, 1845)],                       # the Nuba mountains
            "dinka": [(4785, 1876), (4750, 1875), (4815, 1870)],
        },
    },
    "STATE_BLUE_NILE": {
        "sections": {
            "bedouin": {"pocket": [(4900, 1715, 4)]},                                 # the Butana
            "sudanese": [(4836, 1739), (4866, 1771), (4926, 1740), (4890, 1720), (4850, 1790)],  # Khartoum, the Gezira, Sennar
            "nuba": [(4880, 1830), (4910, 1800), (4860, 1830)],
            "dinka": [(4827, 1874), (4850, 1880), (4830, 1850)],                     # the Upper Nile
        },
        "pops": {
            "nuer": ["dinka"], "beja": ["sudanese"], "misri": ["sudanese"],
        },
    },

    # ---------------------------------------------------------------- Arabia and Mesopotamia
    "STATE_HEDJAZ": {
        "sections": {
            "yemenite": [(5055, 1692), (5070, 1700), (5040, 1670)],                  # Asir
            "mashriqi": [(4941, 1441), (4960, 1480), (5002, 1530), (4991, 1590), (4980, 1560), (5001, 1621)],  # Medina, Jeddah, Mecca
            "bedouin": [(5050, 1480), (5080, 1580), (5100, 1650), (5020, 1450), (5060, 1530)],  # the interior
        },
        "pops": {
            "sudanese": ["mashriqi"], "circassian": ["mashriqi"], "sephardic": ["mashriqi"],
        },
    },
    "STATE_TRANSJORDAN": {
        "sections": {
            "mashriqi": [(4910, 1350), (4905, 1370), (4910, 1390)],                  # Ajloun, Salt, Karak
            "bedouin": [(4930, 1360), (4930, 1385)],
        },
    },
    "STATE_MOSUL": {
        "sections": {
            "assyrian": [(5095, 1235), (5090, 1225)],                                # the Nineveh plain
            "kurdish": [(5110, 1220), (5125, 1235), (5107, 1257), (5122, 1255), (5130, 1270)],
            "mashriqi": [(5071, 1244), (5065, 1260), (5085, 1270)],                  # Mosul and the Jazira
        },
        "pops": {
            "armenian": ["assyrian"], "sephardic": ["assyrian"],
            "turkish": ["kurdish"], "circassian": ["kurdish"], "lacustrine_bantu": ["kurdish"],
            "bedouin": ["mashriqi"],
        },
    },
    "STATE_DEIR_EZ_ZOR": {
        "sections": {
            "kurdish": [(4990, 1225), (5015, 1228)],
            "assyrian": [(5045, 1225), (5055, 1240)],                                # the Khabur
            "mashriqi": [(5019, 1285), (5000, 1260), (5040, 1265), (4985, 1250)],    # the Euphrates
        },
    },
    "STATE_BASRA": {
        "sections": {
            "bedouin": [(5130, 1360), (5135, 1395), (5150, 1420)],                   # the western desert
            "mashriqi": [(5151, 1379), (5157, 1336), (5175, 1360), (5190, 1400), (5189, 1426)],
        },
    },
    "STATE_YEMEN": {
        "sections": {
            "bedouin": {"pocket": [(5280, 1720, 11)]},                               # Hadramawt and Mahra
            "yemenite": [(5150, 1760)],
        },
    },

    # ---------------------------------------------------------------- Europe (second round)
    "STATE_WEST_SWITZERLAND": {
        "sections": {
            "francoprovencal": [(4245, 955), (4255, 965), (4250, 945)],              # Romandy
            "alemannic": [(4270, 940), (4280, 960), (4265, 930)],
        },
    },
    "STATE_FRANCHE_COMTE": {
        "sections": {
            "francoprovencal": {"pocket": [(4245, 960, 1)]},                         # the southern Jura
            "french": [(4235, 935)],
        },
    },
    "STATE_AUVERGNE_LIMOUSIN": {
        "sections": {
            "french": {"pocket": [(4170, 970, 2)]},                                  # the Bourbonnais, the north
            "occitan": [(4150, 990)],
        },
    },
    "STATE_SOUTH_TYROL": {
        "sections": {
            "south_german": {"provinces": ["x039D0F", "xD040E0"]},                    # Bozen and Brixen
            "north_italian": {"provinces": ["x1120FF", "xD0BF60"]},                   # Trentino
        },
    },
    "STATE_BOHEMIA": {
        "sections": {
            "ashkenazi": {"pocket": [(4468, 859, 1)]},
            # the Sudetenland: the rim on Saxony, Silesia, Bavaria and Austria
            "south_german": {"provinces": ["x1D6B94", "x400226", "x67FE18", "x716141", "xA40163", "xD286DB",
                                           "xEE1941", "xF06141", "xF0E041"]},
            "czech": [(4425, 860)],
        },
    },
    "STATE_HIGHLANDS": {
        "sections": {
            "scottish": [(4030, 570), (4040, 560), (4020, 600), (4010, 632)],        # Orkney, Shetland, Caithness, the Moray coast
            "scottish_gaelic": [(3983, 628), (3966, 620), (3960, 650), (3950, 600), (3980, 600), (3970, 670)],
        },
    },
    "STATE_ULSTER": {
        "sections": {
            "scottish": [(3959, 713), (3965, 705), (3962, 725)],                     # Antrim and Down
            "irish": [(3932, 707), (3923, 723), (3948, 729)],
        },
        "pops": {
            "british": ["scottish"],
        },
    },
    "STATE_DOBRUDJA": {
        "sections": {
            "romanian": {"provinces": ["x50F5CB", "x7763F3", "xD9E021", "x7F25CD"]},  # Tulcea, the delta, Constanta
            "bulgarian": {"provinces": ["x316021", "x940C8D", "xA3D7CE", "xB06121"]}, # Silistra, Dobrich, Balchik
        },
        "pops": {
            "ukrainian": ["romanian"],
        },
    },
'''
# Bohemia had a pocket-only entry: drop it (replaced above)
i = t.index('    "STATE_BOHEMIA": {'); j = t.index("\n    },\n", i) + len("\n    },\n")
t = t[:i] + t[j:]
assert t.endswith("    },\n}\n")
t = t[:-2] + add + "".join(new) + "}\n"
open(p, "w", encoding="utf-8", newline="\n").write(t)
print("new SG entries:", len(new))
