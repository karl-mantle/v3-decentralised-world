#!/usr/bin/env python3
"""
Decentralised World - generator for a Victoria 3 mod.

Reads the vanilla game files and writes the mod files.

Usage:
    python3 generate_decentralised_world.py <path to Victoria 3/game> <path to mod folder>

Countries come in three classes (starting tech and laws for each are in class_setup.py):
  * The start nation (START_NATION, Jan Mayen): the only centralised country at game start, on
    one province with a few pops. Its two decisions (player only) open events that spawn the
    Class 1 and 2 nations.
  * Class 1 - recognised centralised states, and Class 2 - unrecognised ones (NATIONS, e.g. England,
    Great Qing). Each spawns on ONE province of its capital state (city hub preferred), keeping the
    pops already there, with its class's tech, its own laws, Frontier Colonisation and the
    colonisation bonuses, and claims on its homeland (see claims below).
  * Class 3 - decentralised, culture-based states, one per culture (DS01, DS02, ...).
    All other land in the world goes to the Class 3 tag of each state's majority culture.
    No other vanilla country is on the map.
Starting diplomacy, treaties, power blocs, armies, lobbies, historical trade, vanilla claims
and the 1836 historical situation (starting journals, events, radicals, debts...) are wiped.
"""
import os, re, sys, glob, colorsys, hashlib, collections, shutil, heapq, math

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from class_setup import CLASSES, NATIONS, START_NATION   # noqa: E402
from state_splits import STATE_SPLITS, SPLIT_CULTURE_ORDER, SPLIT_CAPITALS   # noqa: E402

# ----------------------------------------------------------------- settings
DS_PREFIX = "DS"
DS_DIGITS = 2                     # DS01 ... DS99, DS100 ...
DS_TIER = "principality"
# Class 3 tag names are the plural of the culture name ('Norwegians'); fix odd plurals here
DS_NAME_OVERRIDES = {
    "swedish": "Swedes", "danish": "Danes", "finnish": "Finns", "icelandic": "Icelanders",
    "scottish": "Scots", "czech": "Czechs", "polish": "Poles", "turkish": "Turks", "kurdish": "Kurds",
    "wallonian": "Walloons", "serb": "Serbs", "croat": "Croats", "inuit": "Inuit",
    "han": "Han", "yue": "Yue", "min": "Min", "lao": "Lao", "fur": "Fur", "edo": "Edo", "fon": "Fon",
    "tonga": "Tonga", "tigray": "Tigrayans", "ruanda": "Rwandans", "sinhala": "Sinhalese",
    "oriya": "Odias", "kannada": "Kannadigas", "malayalam": "Malayalis", "javan": "Javanese",
    "mayan": "Maya", "quechua": "Quechua", "aimara": "Aymara", "nez_perce": "Nez Perce",
    "hokan": "Hokan Peoples", "dixie": "Southerners",
    "ibo": "Igbo", "shona": "Shona", "khoisan": "Khoisan", "nilotic": "Nilotes", "mande": "Mande",
    "bidan": "Bidan", "herero": "Herero", "lunda": "Lunda", "makua": "Makua", "mongo": "Mongo",
    "xhosa": "Xhosa", "wolof": "Wolof", "azande": "Azande", "navajo": "Navajo", "tuareg": "Tuareg",
    "siouan": "Sioux", "dakota": "Dakota",
}
COLONY_CREATION_FACTOR = 0.2      # flat bonus (state_colony_growth_creation_factor)
COLONY_SPEED_MULT = 1.0           # +100% colony growth speed
# Define overrides (NPops). Vanilla slows a colony by 1/(1 + 0.25 per 100k people in the
# colonising + colonised states), which stalls colonies in populous Europe/Asia, and a
# one-province country only ever gets the minimum base growth.
COLONY_MIN_BASE_GROWTH = 0.01     # vanilla MIN_BASE_COLONIAL_GROWTH = 0.005
COLONY_POP_MALUS = 0.05           # vanilla COLONY_SPEED_MALUS_PER_POPULATION_INCREMENT = 0.25
COLONY_MAX_GROWTH = 0.04          # vanilla MAX_COLONIAL_GROWTH = 0.02 (per colony per day)
COLONIAL_AFFAIRS_COST_MULT = -1.0 # Class 1/2 pay no bureaucracy for the Colonial Affairs institution
# "Embrace Prosperity" decision (Class 1/2 and countries they release): a one-off boost that
# fades each year. Year N uses the year-1 values times (1 - PROSPERITY_DECAY) ** (N - 1).
PROSPERITY_YEARS = 15
PROSPERITY_DECAY = 0.10
# split states: sections grow out from their anchors over neighbouring provinces; a step costs its
# distance, times these factors when it crosses a terrain change, a mountain edge or a river, so
# section borders follow the land instead of running in straight lines between anchors
SPLIT_TERRAIN_COST = 2.0
SPLIT_MOUNTAIN_COST = 3.0
SPLIT_RIVER_COST = 3.0
PROSPERITY_MODIFIERS = {          # year-1 values
    "state_colony_growth_speed_mult": 1.5,     # +150% colonisation rate
    "state_standard_of_living_add": 10,        # +10 standard of living
    "country_minting_add": 1000,               # minting
}
GOV_ADMIN_LEVEL = 1               # admin building for Class 1/2 tags that have Bureaucracy
# statements stripped from vanilla global history to remove the 1836 historical situation
HISTORY_GLOBAL_DROP = ("add_journal_entry", "add_contextless_journal_entry", "trigger_event",
                       "add_radicals", "add_radicals_in_state", "add_treasury", "add_modifier",
                       "add_involvement", "create_bidirectional_truce")
# tags swapped for another tag everywhere in vanilla history (land, pops, characters...)
TAG_REPLACEMENTS = {"GBR": "ENG"}
MOD_NAME = "Decentralised World"
SUPPORTED_VERSION = "1.15.*"
# -------------------------------------------------------------------------

GAME, MOD = sys.argv[1], sys.argv[2]
C = os.path.join(GAME, "common")
H = os.path.join(C, "history")
BOM = "﻿"
CLASS_OF = {t: v["class"] for t, v in NATIONS.items()}
CENTRAL = list(NATIONS)           # Class 1 and 2 tags: spawned by the start nation, not on the map at start
START = START_NATION["tag"]

# common/, events/ and localization/ are fully generated: clear them so removed outputs don't linger
for _d in ("common", "events", "localization"):
    shutil.rmtree(os.path.join(MOD, _d), ignore_errors=True)

TAG_RE = re.compile(r"\b(c:|region_state:)(%s)\b" % "|".join(TAG_REPLACEMENTS)) if TAG_REPLACEMENTS else None


def read(p):
    with open(p, encoding="utf-8-sig") as f:
        t = f.read()
    # vanilla history is read with replaced tags (GBR -> ENG), so everything generated uses the new tag
    if TAG_RE and os.path.normpath(p).startswith(os.path.normpath(H)):
        t = TAG_RE.sub(lambda m: m.group(1) + TAG_REPLACEMENTS[m.group(2)], t)
    return t


written = set()


def write(rel, text, bom=True):
    written.add(os.path.normpath(rel))
    p = os.path.join(MOD, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write((BOM if bom else "") + text)


def strip_comments(t):
    return re.sub(r"#[^\n]*", "", t)


KEY_RE = re.compile(r'\s*([\w:.\-"@]+)\s*=\s*\{')


def blocks(t):
    """Top-level `key = { ... }` blocks of t -> [(key, body)]. Ignores non-block statements."""
    out, i, n = [], 0, len(t)
    while i < n:
        m = KEY_RE.match(t, i)
        if not m:
            j = t.find("\n", i)
            if j == -1:
                break
            # if the line opens a non-matched brace, skip the whole block
            line = t[i:j]
            if "{" in line and line.count("{") > line.count("}"):
                d, k = line.count("{") - line.count("}"), j
                while d and k < n:
                    if t[k] == "{": d += 1
                    elif t[k] == "}": d -= 1
                    k += 1
                i = k
            else:
                i = j + 1
            continue
        d, j = 1, m.end()
        while d and j < n:
            if t[j] == "{": d += 1
            elif t[j] == "}": d -= 1
            j += 1
        out.append((m.group(1).strip('"'), t[m.end():j - 1]))
        i = j
    return out


def statements(body):
    """Non-block `key = value` statements at top level of body."""
    flat, d = [], 0
    for ch in body:
        if ch == "{":
            if d == 0: flat.append("{")
            d += 1
        elif ch == "}":
            d -= 1
            if d == 0: flat.append("}")
        elif d == 0: flat.append(ch)
    return re.findall(r'([\w:.\-]+)\s*=\s*("[^"]*"|[^\s{}]+)', "".join(flat))


def norm(p):
    return "x" + p.strip('"')[1:].upper()


# ---------------------------------------------------------------- vanilla data
defs = {}
for f in sorted(glob.glob(os.path.join(C, "country_definitions", "*.txt"))):
    for k, b in blocks(strip_comments(read(f))):
        st = dict(statements(b))
        cu = re.search(r"cultures\s*=\s*\{([^}]*)\}", b)
        defs[k] = dict(type=st.get("country_type"), capital=st.get("capital"),
                       cultures=cu.group(1).split() if cu else [])
for t in CENTRAL:
    assert t in defs and defs[t]["capital"], "Class 1/2 tag %s has no vanilla definition with a capital" % t
assert START not in defs, "start nation tag %s is a vanilla tag" % START

regions = {}
for f in glob.glob(os.path.join(GAME, "map_data", "state_regions", "*.txt")):
    for k, b in blocks(strip_comments(read(f))):
        st = dict(statements(b))
        pv = re.search(r"\bprovinces\s*=\s*\{([^}]*)\}", b)
        imp = re.search(r"\bimpassable\s*=\s*\{([^}]*)\}", b)
        regions[k] = dict(
            id=int(st.get("id", 0)),
            provinces=[norm(p) for p in pv.group(1).split()] if pv else [],
            hubs=[norm(st[h]) for h in ("city", "port", "farm", "mine", "wood") if h in st],
            impassable=[norm(p) for p in imp.group(1).split()] if imp else [],
        )

formation = {}       # tag -> dict(major, culture_states, states)
for f in glob.glob(os.path.join(C, "country_formation", "*.txt")):
    for k, b in blocks(strip_comments(read(f))):
        sl = re.search(r"\bstates\s*=\s*\{([^}]*)\}", b)
        formation[k] = dict(major=bool(re.search(r"is_major_formation\s*=\s*yes", b)),
                            culture_states=bool(re.search(r"use_culture_states\s*=\s*yes", b)),
                            states=sl.group(1).split() if sl else [])

states_src = strip_comments(read(os.path.join(H, "states", "00_states.txt")))
states = collections.OrderedDict()
for k, b in blocks(blocks(states_src)[0][1]):
    s = k.replace("s:", "").strip('"')
    owners, extra = [], []
    for kk, bb in blocks(b):
        if kk == "create_state":
            st = dict(statements(bb))
            pv = re.search(r"owned_provinces\s*=\s*\{([^}]*)\}", bb).group(1).split()
            owners.append(dict(tag=st["country"].replace("c:", ""), provs=[norm(p) for p in pv]))
        elif kk != "add_claim":
            extra.append("\t\t%s = {%s}" % (kk, bb))
    for kk, vv in statements(b):
        if kk != "add_claim":            # vanilla claims are dropped
            extra.append("\t\t%s = %s" % (kk, vv))
    states[s] = dict(owners=owners, extra=extra,
                     homeland=re.findall(r"add_homeland\s*=\s*cu:(\w+)", b))

owned = collections.defaultdict(dict)          # vanilla tag -> state -> provs
for s, v in states.items():
    for o in v["owners"]:
        owned[o["tag"]].setdefault(s, []).extend(o["provs"])

state_culture_pops = collections.defaultdict(collections.Counter)   # state -> culture -> pops
for f in glob.glob(os.path.join(H, "pops", "*.txt")):
    top = blocks(strip_comments(read(f)))
    for k, b in blocks(top[0][1]) if top else []:
        for rk, rb in blocks(b):
            for pk, pb in blocks(rb):
                cu = re.search(r"culture\s*=\s*(\w+)", pb)
                sz = re.search(r"size\s*=\s*(\d+)", pb)
                if pk == "create_pop" and cu and sz:
                    state_culture_pops[k.replace("s:", "")][cu.group(1)] += int(sz.group(1))

# ---------------------------------------------------------------- the start nation and Class 1/2
# The start nation holds its one province at game start.
start_prov = norm(START_NATION["province"])
start_state = next(s for s, r in regions.items() if start_prov in r["provinces"])
assert any(start_prov in o["provs"] for o in states[start_state]["owners"]), "start province is unowned in 1836"
taken = {start_prov}
# A Class 1/2 nation spawns on its own vanilla province in its capital state (city hub first); a tag
# absent in 1836 takes the first hub/province of its capital state. Nothing is reserved at start.
cap_state, cap_prov, picked = {}, {}, set(taken)
for t in CENTRAL:
    s = NATIONS[t].get("capital_state") or defs[t]["capital"]
    assert s in regions, "%s: capital state %s does not exist" % (t, s)
    mine = owned[t].get(s, [])
    cands = list(dict.fromkeys(regions[s]["hubs"] + regions[s]["provinces"]))
    pick = next((p for p in cands if p in mine and p not in picked), None) or \
        next((p for p in cands if p not in picked), None)
    cap_state[t], cap_prov[t] = s, pick
    picked.add(pick)

# every other province goes to "@DS", the state's Class 3 tag (resolved below)
new_owners = {}      # state -> OrderedDict(tag -> [provs])
for s, v in states.items():
    no = collections.OrderedDict()
    if s == start_state:
        no[START] = [start_prov]
    rest = list(dict.fromkeys(p for o in v["owners"] for p in o["provs"] if p not in taken))
    if rest:
        no["@DS"] = rest
    new_owners[s] = no

# ---------------------------------------------------------------- Class 3: one tag per culture
ds_states = sorted((s for s in new_owners if new_owners[s].get("@DS")),
                   key=lambda s: regions.get(s, {}).get("id", 99999))
majority = {s: c.most_common(1)[0][0] for s, c in state_culture_pops.items() if c}

# split states (state_splits.py). A section is a list of anchors, or a dict with any of:
# anchors, provinces, releasable (a tag in country_creation listing provinces), hub_ring (the
# state's hub provinces and their neighbours), impassable (the state's impassable provinces), owners
# (the provinces vanilla tags held in 1836), terrain (the state's provinces of those terrain types), pocket
# (the n provinces nearest a point). Fixed provinces are taken first, in section
# order; every other province is grown into from the anchors (see grow()).
TOOLS = os.path.dirname(os.path.abspath(__file__))
centroid, adjacent = {}, collections.defaultdict(set)
with open(os.path.join(TOOLS, "province_centroids.csv")) as fh:
    for line in fh.read().split("\n")[1:]:
        if line:
            pid, x, y, _n = line.split(",")
            centroid[pid] = (int(x), int(y))
with open(os.path.join(TOOLS, "province_adjacency.csv")) as fh:
    for line in fh.read().split("\n")[1:]:
        if line:
            a, b = line.split(",")
            adjacent[a].add(b)
            adjacent[b].add(a)
releasable_provs = {}
for f in glob.glob(os.path.join(C, "country_creation", "*.txt")):
    for k, b in blocks(strip_comments(read(f))):
        pv = re.search(r"\bprovinces\s*=\s*\{([^}]*)\}", b)
        if pv:
            releasable_provs[k] = [norm(x) for x in pv.group(1).split()]
vanilla_1836 = collections.defaultdict(list)    # (state, vanilla tag) -> provinces it owns in 1836
for f in glob.glob(os.path.join(GAME, "common", "history", "states", "*.txt")):
    parts = re.split(r"\bs:(STATE_\w+)\s*=", strip_comments(read(f)))
    for i in range(1, len(parts), 2):
        for tag, provs in re.findall(r"country\s*=\s*c:(\w+)\s*owned_provinces\s*=\s*\{([^}]*)\}", parts[i + 1]):
            vanilla_1836[(parts[i], tag)] += [norm(x) for x in provs.split()]
river_pairs = set()
with open(os.path.join(TOOLS, "province_rivers.csv")) as fh:
    for line in fh.read().split("\n")[1:]:
        if line:
            a, b = line.split(",")
            river_pairs.add((a, b))
            river_pairs.add((b, a))
terrain = dict((norm(k), v) for k, v in re.findall(r'^(x[0-9A-Fa-f]{6})\s*=\s*"(\w+)"',
                                                   read(os.path.join(GAME, "map_data", "province_terrains.txt")), re.M))


def step_cost(a, b):
    (ax, ay), (bx, by) = centroid[a], centroid[b]
    c = math.hypot(ax - bx, ay - by)
    ta, tb = terrain.get(a), terrain.get(b)
    if ta != tb:
        c *= SPLIT_MOUNTAIN_COST if "mountain" in (ta, tb) else SPLIT_TERRAIN_COST
    if (a, b) in river_pairs:
        c *= SPLIT_RIVER_COST
    return c


def grow(free, anchors):
    """Assign free provinces to the anchor cultures by cheapest path over neighbouring free provinces
    (a multi-source Dijkstra seeded at the province nearest each anchor). Provinces no path reaches
    (islands) go to the nearest anchor."""
    free_set = set(free)
    best, owner, heap = {}, {}, []
    for c, (ax, ay) in anchors:
        seed = min(free, key=lambda pv: (centroid[pv][0] - ax) ** 2 + (centroid[pv][1] - ay) ** 2)
        d = math.hypot(centroid[seed][0] - ax, centroid[seed][1] - ay)
        if d < best.get(seed, float("inf")):
            best[seed], owner[seed] = d, c
            heapq.heappush(heap, (d, seed, c))
    while heap:
        d, pv, c = heapq.heappop(heap)
        if d > best[pv] or owner[pv] != c:
            continue
        for nb in adjacent[pv]:
            if nb in free_set:
                nd = d + step_cost(pv, nb)
                if nd < best.get(nb, float("inf")):
                    best[nb], owner[nb] = nd, c
                    heapq.heappush(heap, (nd, nb, c))
    for pv in free:
        if pv not in owner:
            x, y = centroid[pv]
            owner[pv] = min(anchors, key=lambda ca: (x - ca[1][0]) ** 2 + (y - ca[1][1]) ** 2)[0]
    return owner


def section_spec(v):
    return v if isinstance(v, dict) else {"anchors": v}


ds_sections = {}     # state -> OrderedDict(culture -> provs)
for s in ds_states:
    sp = STATE_SPLITS.get(s)
    if not sp:
        ds_sections[s] = {majority.get(s) or (states[s]["homeland"] or ["british"])[0]: new_owners[s]["@DS"]}
        continue
    free = list(new_owners[s]["@DS"])
    sec = collections.OrderedDict((c, []) for c in sp["sections"])
    for c, v in sp["sections"].items():
        v = section_spec(v)
        fixed = set(norm(x) for x in v.get("provinces", []))
        if v.get("releasable"):
            fixed |= set(releasable_provs[v["releasable"]])
        if v.get("hub_ring"):
            hubs = set(regions[s]["hubs"])
            fixed |= hubs | set(n for h in hubs for n in adjacent[h])
        if v.get("impassable"):
            fixed |= set(regions[s]["impassable"])
        if v.get("terrain"):                # every province of these terrain types (e.g. jungle)
            fixed |= set(pv for pv in free if terrain.get(pv) in v["terrain"])
        for tag in v.get("owners", []):     # the provinces this tag held in vanilla's 1836
            fixed |= set(vanilla_1836.get((s, tag), []))
        for px, py, n in v.get("pocket", []):   # the n free provinces nearest a point
            near = sorted((pv for pv in free if pv not in fixed),
                          key=lambda pv: (centroid[pv][0] - px) ** 2 + (centroid[pv][1] - py) ** 2)
            fixed |= set(near[:n])
        sec[c] +=[pv for pv in free if pv in fixed]
        free = [pv for pv in free if pv not in fixed]
    anchors = [(c, a) for c, v in sp["sections"].items() for a in section_spec(v).get("anchors", [])]
    assert anchors or not free, "state_splits.py: %s has provinces left but no anchors" % s
    if free:
        owner = grow(free, anchors)
        for pv in free:
            sec[owner[pv]].append(pv)
    ds_sections[s] = collections.OrderedDict((c, pv) for c, pv in sec.items() if pv)
for s in STATE_SPLITS:
    assert s in ds_sections, "state_splits.py: %s is not a Class 3 state" % s

# tag numbers stay stable: cultures are numbered by the first state they are the vanilla majority
# of (whether or not they still own land), then cultures that only own split sections, in the
# pinned SPLIT_CULTURE_ORDER, then any new ones in state_splits.py order (add those to the end of
# SPLIT_CULTURE_ORDER). A culture left with no land gets no tag, leaving a gap in the numbering.
numbering = list(dict.fromkeys(majority.get(s) or (states[s]["homeland"] or ["british"])[0] for s in ds_states))
numbering = list(dict.fromkeys(numbering + SPLIT_CULTURE_ORDER + [c for s in STATE_SPLITS for c in ds_sections[s]]))
ds_of_culture = {c: "%s%0*d" % (DS_PREFIX, DS_DIGITS, i + 1) for i, c in enumerate(numbering)}
landed = set(c for s in ds_states for c in ds_sections[s])
ds_cultures = [c for c in numbering if c in landed]
ds_tags = [ds_of_culture[c] for c in ds_cultures]
ds_info = {ds_of_culture[c]: dict(culture=c, states=[s for s in ds_states if c in ds_sections[s]])
           for c in ds_cultures}
for t, e in ds_info.items():   # capital: the state with most of the culture's pops, unless pinned
    e["capital"] = SPLIT_CAPITALS.get(e["culture"]) or max(e["states"], key=lambda s: state_culture_pops[s][e["culture"]])
    assert e["capital"] in e["states"], "state_splits.py: SPLIT_CAPITALS %s is not held by %s" % (e["capital"], t)
ds_set = set(ds_tags)
for s, no in new_owners.items():
    if "@DS" in no:
        del no["@DS"]
        for c, pv in ds_sections[s].items():
            no[ds_of_culture[c]] = pv


def ds_targets(s, culture):
    """[(Class 3 tag, share)] that a state's pops of this culture go to. In a split state a
    culture goes to the sections its `pops` entry lists, else its own section, else the `*`
    entry, else the majority culture's section, else all sections; shares are by province count,
    or as given when the `pops` entry is a dict (culture -> share)."""
    sec = ds_sections[s]
    if len(sec) == 1:
        return [(ds_of_culture[next(iter(sec))], 1.0)]
    pm = STATE_SPLITS[s].get("pops", {})
    to = pm.get(culture) or ([culture] if culture in sec else None) or pm.get("*") or \
        ([majority[s]] if majority.get(s) in sec else list(sec))
    if isinstance(to, dict):
        w = {c: f for c, f in to.items() if c in sec}
        if w:
            return [(ds_of_culture[c], f / sum(w.values())) for c, f in w.items()]
        to = list(sec)
    to = [c for c in to if c in sec] or list(sec)
    n = sum(len(sec[c]) for c in to)
    return [(ds_of_culture[c], len(sec[c]) / n) for c in to]

# ---------------------------------------------------------------- claims (Class 1/2, added on spawn)
# Capital state, plus:
#  - culture-state releasables (no defined state list) and unions (major formables): every
#    homeland state of every primary culture;
#  - formables with a defined state list (e.g. England): those states.
claims = collections.defaultdict(set)      # state -> tags
claim_basis = {}
for t in CENTRAL:
    fm = formation.get(t)
    if fm and fm["states"] and not fm["major"]:
        targets, claim_basis[t] = fm["states"], "defined formation states"
    else:
        cults = set(defs[t]["cultures"])
        targets = [s for s, v in states.items() if cults & set(v["homeland"])]
        claim_basis[t] = "homelands of " + ", ".join(defs[t]["cultures"])
    for s in list(targets) + [cap_state[t]]:
        if s in states:
            claims[s].add(t)

# ---------------------------------------------------------------- states file
out = ["STATES = {"]
for s, v in states.items():
    out.append("\ts:%s = {" % s)
    for t, provs in new_owners[s].items():
        out.append("\t\tcreate_state = {\n\t\t\tcountry = c:%s\n\t\t\towned_provinces = { %s }\n\t\t}"
                   % (t, " ".join(provs)))
    out.append("")
    out.extend(v["extra"])
    out.append("\t}")
out.append("}")
write("common/history/states/00_states.txt", "\n".join(out) + "\n")

# ---------------------------------------------------------------- pops


def scale_pop(body, f):
    m = re.search(r"size\s*=\s*(\d+)", body)
    n = int(round(int(m.group(1)) * f))
    return re.sub(r"size\s*=\s*\d+", "size = %d" % n, body) if n > 0 else None


for f in sorted(glob.glob(os.path.join(H, "pops", "*.txt"))):
    top = blocks(strip_comments(read(f)))
    if not top:
        continue
    out = ["POPS = {"]
    for k, b in blocks(top[0][1]):
        s = k.replace("s:", "")
        if s not in states:
            continue
        bucket = collections.OrderedDict((t, []) for t in new_owners[s])
        has_ds = s in ds_sections

        def to_ds(pb, f=1.0, conv=True):
            cu = re.search(r"culture\s*=\s*(\w+)", pb).group(1)
            new = conv and STATE_SPLITS.get(s, {}).get("convert", {}).get(cu)
            if isinstance(new, dict):   # `convert` shares: part of these pops change culture
                for nc, sh in new.items():
                    to_ds(re.sub(r"culture\s*=\s*\w+", "culture = " + nc, pb), f * sh, False)
                f *= 1 - sum(new.values())
                if f <= 0:
                    return
            elif new:   # state_splits.py `convert`: these pops change culture
                pb, cu = re.sub(r"culture\s*=\s*\w+", "culture = " + new, pb), new
            for target, share in ds_targets(s, cu):
                part = pb if f * share == 1.0 else scale_pop(pb, f * share)
                if part:
                    bucket[target].append(part)

        for rk, rb in blocks(b):
            t = rk.replace("region_state:", "")
            for pb in (pb for pk, pb in blocks(rb) if pk == "create_pop"):
                if has_ds:
                    to_ds(pb)
                else:
                    bucket[next(iter(bucket))].append(pb)
        if has_ds:      # state_splits.py `add_pops`: peoples vanilla leaves out entirely
            for cu, n in STATE_SPLITS.get(s, {}).get("add_pops", {}).items():
                to_ds("\n\t\t\t\tculture = %s\n\t\t\t\tsize = %d\n\t\t\t" % (cu, n))
        if s == start_state:        # the start nation: just enough pops to function
            bucket[START].append("\n\t\t\t\tculture = %s\n\t\t\t\tsize = %d\n\t\t\t"
                                 % (START_NATION["culture"], START_NATION["pops"]))
        out.append("\ts:%s = {" % s)
        for t, pops in bucket.items():
            if pops:
                out.append("\t\tregion_state:%s = {" % t)
                for pb in pops:
                    out.append("\t\t\tcreate_pop = {")
                    out.extend("\t\t\t\t" + l.strip() for l in pb.strip().splitlines() if l.strip())
                    out.append("\t\t\t}")
                out.append("\t\t}")
        out.append("\t}")
    out.append("}")
    write("common/history/pops/" + os.path.basename(f), "\n".join(out) + "\n")
write("common/history/pops/100_pops_example.txt", "POPS = {\n}\n")

# ---------------------------------------------------------------- buildings
# All vanilla starting buildings are wiped. Class 1/2 nations get an admin building when they
# spawn (if their class has Bureaucracy).
for f in sorted(glob.glob(os.path.join(H, "buildings", "*.txt"))):
    write("common/history/buildings/" + os.path.basename(f), "BUILDINGS = {\n}\n")

# ---------------------------------------------------------------- Class 3 definitions and flags
def color_for(tag):
    h = int(hashlib.md5(tag.encode()).hexdigest()[:8], 16)
    r, g, b = colorsys.hsv_to_rgb((h % 360) / 360.0, 0.35 + (h >> 9) % 35 / 100.0, 0.55 + (h >> 17) % 35 / 100.0)
    return "%d %d %d" % (r * 255, g * 255, b * 255)


def parse_color(b):
    """A Paradox colour (`hsv{ }` 0-1, `hsv360{ }`, `rgb{ }` or bare `{ }`, ints 0-255 or floats 0-1)
    as an "r g b" string of 0-255 ints, or None."""
    m = re.search(r"\bcolor\s*=\s*(hsv360|hsv|rgb)?\s*\{\s*([\d.]+)\s+([\d.]+)\s+([\d.]+)\s*\}", b)
    if not m:
        return None
    kind, v = m.group(1), [float(x) for x in m.group(2, 3, 4)]
    if kind == "hsv360":
        rgb = colorsys.hsv_to_rgb(v[0] / 360.0, v[1] / 100.0, v[2] / 100.0)
    elif kind == "hsv":
        rgb = colorsys.hsv_to_rgb(*v)
    elif all(x <= 1.0 for x in v) and any("." in x for x in m.group(2, 3, 4)):
        rgb = v                                   # rgb as 0-1 floats
    else:
        rgb = [x / 255.0 for x in v]
    return "%d %d %d" % tuple(round(min(max(x, 0.0), 1.0) * 255) for x in rgb)


culture_rgb = {}
for f in glob.glob(os.path.join(C, "cultures", "*.txt")):
    for k, b in blocks(strip_comments(read(f))):
        c = parse_color(b)
        if c:
            culture_rgb[k] = c
missing = sorted(set(e["culture"] for e in ds_info.values()) - set(culture_rgb))
assert not missing, "no culture colour read for %s" % missing

defs_out, coa_out = [], []
for t in ds_tags:
    e = ds_info[t]
    e["rgb"] = culture_rgb.get(e["culture"]) or color_for(t)
    defs_out.append("%s = {\n\tcolor = { %s }\n\tcountry_type = decentralized\n\ttier = %s\n\tcultures = { %s }\n\tcapital = %s\n}\n"
                    % (t, e["rgb"], DS_TIER, e["culture"], e["capital"]))
    h, sat, val = colorsys.rgb_to_hsv(*(int(x) / 255.0 for x in e["rgb"].split()))   # flags use hsv360
    coa_out.append('%s = {\n\tpattern = "pattern_solid.tga"\n\tcolor1 = hsv360 { %d %d %d }\n}\n'
                   % (t, round(h * 360) % 360, round(sat * 100), round(val * 100)))
defs_out.append("%s = {\n\tcolor = { %s }\n\tcountry_type = recognized\n\ttier = principality\n\tcultures = { %s }\n\tcapital = %s\n}\n"
                % (START, START_NATION["color"], START_NATION["culture"], start_state))
h, sat, val = colorsys.rgb_to_hsv(*(int(x) / 255.0 for x in START_NATION["color"].split()))
coa_out.append('%s = {\n\tpattern = "pattern_solid.tga"\n\tcolor1 = hsv360 { %d %d %d }\n}\n'
               % (START, round(h * 360) % 360, round(sat * 100), round(val * 100)))
write("common/country_definitions/zz_dw_ds_countries.txt", "\n".join(defs_out))
write("common/coat_of_arms/coat_of_arms/zz_dw_ds_flags.txt", "\n".join(coa_out))

# ---------------------------------------------------------------- country history
# Vanilla country history is wiped; every country's tech, laws, effects and tax come from
# class_setup.py. Class 1/2 also always get Colonization, Frontier Colonization and the charter.
for f in glob.glob(os.path.join(H, "countries", "*.txt")):
    write("common/history/countries/" + os.path.basename(f), "COUNTRIES = {\n}\n")


def class_lines(t, cls):
    """Effect lines giving tag t its class's technology, its laws, effects and tax level."""
    c = CLASSES[cls]
    techs = list(c["technologies"])
    laws = list(NATIONS[t]["laws"] if cls in (1, 2) else c["laws"])
    lines = ["add_technology_researched = %s" % x for x in techs]
    if cls in (1, 2):
        if "colonization" not in techs:
            lines.append("add_technology_researched = colonization")
        laws = [l for l in laws if l not in ("law_colonial_resettlement", "law_colonial_exploitation",
                                             "law_no_colonial_affairs")]
        if "law_frontier_colonization" not in laws:
            laws.append("law_frontier_colonization")
    lines += ["activate_law = law_type:%s" % l for l in laws]
    lines += ["%s = yes" % e for e in c["effects"]]
    tax = NATIONS[t].get("tax_level", c.get("tax_level")) if cls in (1, 2) else c.get("tax_level")
    if tax:
        lines.append("set_tax_level = %s" % tax)
    if cls in (1, 2):
        lines.append("add_modifier = { name = dw_frontier_charter }")
        lines.append("set_variable = dw_centralised")   # unlocks the dw decisions; passed on to released countries
    return lines


def class_block(t, cls):
    return "\tc:%s ?= {\n%s\n\t}" % (t, "\n".join("\t\t" + l for l in class_lines(t, cls)))


out = ["COUNTRIES = {"]
out.append("\tc:%s ?= {\n\t\tset_variable = dw_start_nation\n\t}" % START)   # unlocks the spawn decisions
out += [class_block(t, 3) for t in ds_tags]
out.append("}")
write("common/history/countries/zz_dw_setup.txt", "\n".join(out) + "\n")

out = ["POPULATION = {"]
for t in ds_tags:
    out.append("\tc:%s ?= {\n\t\teffect_starting_pop_wealth_low = yes\n\t\teffect_starting_pop_literacy_baseline = yes\n\t}" % t)
out.append("}")
write("common/history/population/zz_dw_ds_population.txt", "\n".join(out) + "\n")

write("common/static_modifiers/zz_dw_static_modifiers.txt",
      "dw_frontier_charter = {\n\ticon = gfx/interface/icons/timed_modifier_icons/modifier_flag_positive.dds\n"
      "\tstate_colony_growth_creation_factor = %s\n\tstate_colony_growth_speed_mult = %s\n"
      "\tcountry_institution_cost_institution_colonial_affairs_mult = %s\n}\n"
      % (COLONY_CREATION_FACTOR, COLONY_SPEED_MULT, COLONIAL_AFFAIRS_COST_MULT))
write("common/defines/zz_dw_defines.txt",
      "NPops = {\n\tMIN_BASE_COLONIAL_GROWTH = %s\n\tCOLONY_SPEED_MALUS_PER_POPULATION_INCREMENT = %s\n"
      "\tMAX_COLONIAL_GROWTH = %s\n}\n"
      % (COLONY_MIN_BASE_GROWTH, COLONY_POP_MALUS, COLONY_MAX_GROWTH))

# ---------------------------------------------------------------- decisions
# Prosperity modifiers: one static modifier per year, swapped yearly by the dw_prosperity_step on_action
prosperity_mods = []
for n in range(1, PROSPERITY_YEARS + 1):
    f = (1 - PROSPERITY_DECAY) ** (n - 1)
    body = "".join("\t%s = %s\n" % (k, round(v * f, 3)) for k, v in PROSPERITY_MODIFIERS.items())
    prosperity_mods.append("dw_prosperity_%d = {\n\ticon = gfx/interface/icons/timed_modifier_icons/modifier_flag_positive.dds\n%s}\n" % (n, body))
with open(os.path.join(MOD, "common/static_modifiers/zz_dw_static_modifiers.txt"), "a", encoding="utf-8", newline="\n") as fh:
    fh.write("\n" + "\n".join(prosperity_mods))

write("common/decisions/zz_dw_decisions.txt", """# Embrace Prosperity: once per country, PROSPERITY_YEARS years of fading bonuses
dw_embrace_prosperity_decision = {
	is_shown = {
		has_variable = dw_centralised
		NOT = { has_variable = dw_prosperity_taken }
	}
	possible = {
		has_variable = dw_centralised
	}
	when_taken = {
		set_variable = dw_prosperity_taken
		set_variable = { name = dw_prosperity_active years = %(years)d }
		set_variable = { name = dw_prosperity_year value = 1 }
		add_modifier = { name = dw_prosperity_1 days = 400 }
		trigger_event = { on_action = dw_prosperity_step years = 1 }
	}
	ai_chance = { value = 1000 }
}

# While prosperous: incorporate every owned state at once
dw_incorporate_states_decision = {
	is_shown = {
		has_variable = dw_prosperity_active
	}
	possible = {
		any_scope_state = { is_incorporated = no }
	}
	when_taken = {
		every_scope_state = {
			limit = { is_incorporated = no }
			set_state_type = incorporated
		}
	}
	ai_chance = { value = 1000 }
}

# Once per country: claim every state region that is a homeland of our primary cultures
dw_homeland_claims_decision = {
	is_shown = {
		has_variable = dw_centralised
		NOT = { has_variable = dw_homeland_claims_taken }
	}
	possible = {
		has_variable = dw_centralised
	}
	when_taken = {
		set_variable = dw_homeland_claims_taken
		every_state = {
			limit = {
				is_homeland_of_country_cultures = ROOT
				NOT = { owner = ROOT }
			}
			state_region = { add_claim = ROOT }
		}
	}
	ai_chance = { value = 1000 }
}
""" % {"years": PROSPERITY_YEARS})

step = ["dw_prosperity_step = {", "\teffect = {",
        "\t\tchange_variable = { name = dw_prosperity_year add = 1 }"]
step += ["\t\tif = { limit = { has_modifier = dw_prosperity_%d } remove_modifier = dw_prosperity_%d }" % (n, n)
         for n in range(1, PROSPERITY_YEARS + 1)]
step += ["\t\tif = { limit = { var:dw_prosperity_year = %d } add_modifier = { name = dw_prosperity_%d days = 400 } }" % (n, n)
         for n in range(2, PROSPERITY_YEARS + 1)]
step += ["\t\tif = {", "\t\t\tlimit = { var:dw_prosperity_year <= %d }" % PROSPERITY_YEARS,
         "\t\t\ttrigger_event = { on_action = dw_prosperity_step years = 1 }",
         "\t\t}", "\t\telse = { remove_variable = dw_prosperity_year }", "\t}", "}"]
released = "\n".join("%s = {\n\ton_actions = { dw_on_country_released }\n}" % k for k in (
    "on_country_released_as_independent", "on_country_released_as_own_subject",
    "on_country_released_as_overlord_subject", "on_country_released_as_company_subject"))
write("common/on_actions/zz_dw_on_actions.txt", released + """

# Root = releasing country, scope:target = released country.
# A country released by a centralised (Class 1/2-descended) country gets the dw decisions and,
# if the releaser has it, the Frontier Charter. It starts with its own unused decisions.
dw_on_country_released = {
	effect = {
		if = {
			limit = { has_variable = dw_centralised }
			scope:target ?= { set_variable = dw_centralised }
		}
		if = {
			limit = {
				has_modifier = dw_frontier_charter
				scope:target ?= { NOT = { has_modifier = dw_frontier_charter } }
			}
			scope:target ?= { add_modifier = { name = dw_frontier_charter } }
		}
	}
}

""" + "\n".join(step) + "\n")

# ---------------------------------------------------------------- spawning Class 1/2 nations
# The start nation's two decisions (player only) open an event per class; each option spawns one
# nation that doesn't exist yet on its capital province, with its class setup, an admin building
# (if its class has Bureaucracy) and its claims.
def spawn_option(t):
    on = ["save_scope_as = dw_spawned"] + class_lines(t, CLASS_OF[t])
    if "tech_bureaucracy" in CLASSES[CLASS_OF[t]]["technologies"]:
        on.append("capital = { create_building = { building = building_government_administration level = %d } }"
                  % GOV_ADMIN_LEVEL)
    on += ["s:%s = { add_claim = scope:dw_spawned }" % s for s in sorted(s for s, ts in claims.items() if t in ts)]
    return ("\toption = {\n\t\tname = dw_spawn.option.%s\n\t\ttrigger = { NOT = { exists = c:%s } }\n"
            "\t\tcreate_country = {\n\t\t\ttag = %s\n\t\t\tprovince = p:%s\n\t\t\ton_created = {\n%s\n\t\t\t}\n\t\t}\n\t}"
            % (t, t, t, cap_prov[t], "\n".join("\t\t\t\t" + l for l in on)))


ev = ["namespace = dw_spawn", ""]
dec = []
for cls in (1, 2):
    tags = [t for t in CENTRAL if CLASS_OF[t] == cls]
    ev.append("""dw_spawn.%d = {
	type = country_event
	title = dw_spawn.%d.t
	desc = dw_spawn.%d.d
	flavor = dw_spawn.%d.f
	event_image = {
		video = "votp_monarch_holding_court"
	}
	on_created_soundeffect = "event:/SFX/UI/Alerts/event_appear"
	icon = "gfx/interface/icons/event_icons/event_map.dds"
	duration = 3
%s
	option = {
		name = dw_spawn.option.none
		default_option = yes
	}
}
""" % (cls, cls, cls, cls, "\n".join(spawn_option(t) for t in tags)))
    dec.append("""dw_add_class_%d_nations_decision = {
	is_shown = {
		has_variable = dw_start_nation
		is_ai = no
	}
	possible = {
		OR = {
%s
		}
	}
	when_taken = {
		trigger_event = { id = dw_spawn.%d popup = yes }
	}
	ai_chance = { value = 0 }
}
""" % (cls, "\n".join("\t\t\tNOT = { exists = c:%s }" % t for t in tags), cls))
write("events/dw_spawn_events.txt", "\n".join(ev))
write("common/decisions/zz_dw_spawn_decisions.txt", "\n".join(dec))

# ---------------------------------------------------------------- wipes
WIPES = {
    "diplomacy": "DIPLOMACY", "military_formations": "MILITARY_FORMATIONS",
    "military_deployments": "MILITARY_DEPLOYMENTS", "diplomatic_plays": "DIPLOMATIC_PLAYS",
    "treaties": "TREATIES", "power_blocs": "POWER_BLOCS", "trade": "TRADE", "lobbies": "LOBBIES",
}
for d, key in WIPES.items():
    for f in glob.glob(os.path.join(H, d, "*.txt")):
        write("common/history/%s/%s" % (d, os.path.basename(f)), "%s = {\n}\n" % key)


def drop_statements(t, keys):
    """Remove every `key = value` / `key = { ... }` statement whose key is in keys, at any depth."""
    pat = re.compile(r"(?<![\w:.])(%s)\s*\??=\s*" % "|".join(map(re.escape, keys)))
    out, i, dropped = [], 0, collections.Counter()
    while True:
        m = pat.search(t, i)
        if not m:
            out.append(t[i:])
            break
        out.append(t[i:m.start()])
        j = m.end()
        if t[j] == "{":
            d, j = 1, j + 1
            while d:
                d += {"{": 1, "}": -1}.get(t[j], 0)
                j += 1
        else:
            j = re.compile(r"\S+").match(t, j).end()
        dropped[m.group(1)] += 1
        i = j
    return "".join(out), dropped


# 1836 situation in global history: starting journals, events, radicals, debts, modifiers,
# truces and involvement. Identity variables and ideologies stay.
hist_dropped = collections.Counter()
for f in glob.glob(os.path.join(H, "global", "*.txt")):
    new, dropped = drop_statements(strip_comments(read(f)), HISTORY_GLOBAL_DROP)
    write("common/history/global/" + os.path.basename(f), new.lstrip(BOM))
    hist_dropped.update(dropped)

# ---------------------------------------------------------------- localisation
vanilla_loc = {}
for f in glob.glob(os.path.join(GAME, "localization", "english", "**", "*.yml"), recursive=True):
    for m in re.finditer(r'^\s*([\w.]+):\d*\s*"(.*)"', read(f), re.M):
        vanilla_loc.setdefault(m.group(1), m.group(2))


def plural(name):
    """'Norwegian' -> 'Norwegians'; leaves 'Swiss', 'Chinese', 'Maasai' alone."""
    if not name or name[-1] in "siuyz" or name.endswith(("ese", "sh", "ch", "x")):
        return name
    return name + "s"


loc = ["l_english:"]
for t in ds_tags:
    c = ds_info[t]["culture"]
    adj = vanilla_loc.get(c, c.replace("_", " ").title())
    ds_info[t]["name"] = n = DS_NAME_OVERRIDES.get(c, plural(adj))
    loc += [' %s: "%s"' % (t, n), ' %s_ADJ: "%s"' % (t, adj), ' %s_FLAVOR_TEXT: "$DECENTRALIZED_FLAVOR_TEXT$"' % t]
loc += [' dw_frontier_charter: "Frontier Charter"',
        ' dw_frontier_charter_desc: "Our people have been granted broad licence to settle the lands beyond our borders."']
loc += [
    ' dw_embrace_prosperity_decision: "Embrace Prosperity"',
    ' dw_embrace_prosperity_decision_desc: "Throw open the granaries and the mints. For %d years our nation will grow and settle as never before, though the boom fades a little each year. This can only be done once."' % PROSPERITY_YEARS,
    ' dw_embrace_prosperity_decision_tooltip: "Grants %d years of Prosperity, weakening by %d%% each year."' % (PROSPERITY_YEARS, round(PROSPERITY_DECAY * 100)),
    ' dw_incorporate_states_decision: "Incorporate Our Lands"',
    ' dw_incorporate_states_decision_desc: "While prosperity lasts, we can bring all our unincorporated lands fully into the nation."',
    ' dw_incorporate_states_decision_tooltip: "All our unincorporated states become incorporated."',
    ' dw_homeland_claims_decision: "Claim Our Homelands"',
    ' dw_homeland_claims_decision_desc: "Declare that every homeland of our people belongs within our borders. This can only be done once."',
    ' dw_homeland_claims_decision_tooltip: "We gain a claim on every state that is a homeland of our primary cultures."',
]
loc += [' %s: "%s"' % (START, START_NATION["name"]), ' %s_ADJ: "%s"' % (START, START_NATION["name"])]
for cls, kind in ((1, "recognised"), (2, "unrecognised")):
    loc += [
        ' dw_add_class_%d_nations_decision: "Add Class %d Nations"' % (cls, cls),
        ' dw_add_class_%d_nations_decision_desc: "Choose a %s centralised nation to place on the map, on one province of its capital state."' % (cls, kind),
        ' dw_add_class_%d_nations_decision_tooltip: "Opens a choice of Class %d nations that are not yet on the map."' % (cls, cls),
        ' dw_spawn.%d.t: "Add a Class %d Nation"' % (cls, cls),
        ' dw_spawn.%d.d: "Which %s nation shall rise from its capital?"' % (cls, kind),
        ' dw_spawn.%d.f: "It begins with a single province and Frontier Colonisation."' % cls,
    ]
loc += [' dw_spawn.option.%s: "%s"' % (t, NATIONS[t].get("label") or vanilla_loc.get(t, t)) for t in CENTRAL]
loc += [' dw_spawn.option.none: "None for now"']
loc += [' dw_prosperity_%d: "Prosperity (Year %d)"' % (n, n) for n in range(1, PROSPERITY_YEARS + 1)]
loc += [' dw_prosperity_%d_desc: "A boom of settlement and wealth, fading with each passing year."' % n for n in range(1, PROSPERITY_YEARS + 1)]
write("localization/english/dw_l_english.yml", "\n".join(loc) + "\n")

# vanilla history files that mention a replaced tag and weren't generated above: override them
# with the tag swapped so characters, population, governments etc. carry over (GBR -> ENG)
if TAG_RE:
    for f in glob.glob(os.path.join(H, "**", "*.txt"), recursive=True):
        rel = os.path.join("common", "history", os.path.relpath(f, H))
        with open(f, encoding="utf-8-sig") as fh:
            raw = fh.read()
        if os.path.normpath(rel) not in written and TAG_RE.search(raw):
            write(rel, read(f))

write(".metadata/metadata.json", """{
  "name": "%s",
  "id": "",
  "version": "1.0.0",
  "supported_game_version": "%s",
  "short_description": "The whole world is decentralised: from Jan Mayen, spawn centralised states on a single province with Frontier Colonisation, among culture-based decentralised peoples.",
  "tags": [],
  "relationships": [],
  "game_custom_data": {
    "multiplayer_synchronized": true
  }
}
""" % (MOD_NAME, SUPPORTED_VERSION), bom=False)

# ---------------------------------------------------------------- report
rep = ["Decentralised World - generation report", ""]
rep.append("Start nation: %s (%s) on %s in %s" % (START, START_NATION["name"], start_prov, start_state))
rep.append("Class 1 (recognised, spawnable): %s" % ", ".join(t for t in CENTRAL if CLASS_OF[t] == 1))
rep.append("Class 2 (unrecognised, spawnable): %s" % ", ".join(t for t in CENTRAL if CLASS_OF[t] == 2))
rep.append("Class 3 (decentralised, one per majority culture): %d (%s .. %s), covering %d states"
           % (len(ds_tags), ds_tags[0], ds_tags[-1], len(ds_states)))
rep.append("")
rep.append("Class 1/2 nations, spawned from the start nation (tag, class, capital state, province, claims):")
for t in CENTRAL:
    cl = sorted(s for s, ts in claims.items() if t in ts)
    rep.append("  %s  class %d  %-28s %s  %d claims (%s): %s" % (
        t, CLASS_OF[t], cap_state[t], cap_prov[t], len(cl), claim_basis[t],
        " ".join(x.replace("STATE_", "") for x in cl)))
rep.append("")
rep.append("Stripped from vanilla global history: " +
           ", ".join("%s x%d" % kv for kv in sorted(hist_dropped.items())))
rep.append("")
rep.append("Class 3 tags (tag, name, culture, flag/map colour, capital, states):")
for t in ds_tags:
    e = ds_info[t]
    rep.append("  %s  %-24s %-20s %-12s %s  [%s]" % (t, e["name"], e["culture"], e["rgb"], e["capital"],
                                                     " ".join(x.replace("STATE_", "") for x in e["states"])))
write("dw_generation_report.txt", "\n".join(rep) + "\n", bom=False)
print("\n".join(rep[:5]))
