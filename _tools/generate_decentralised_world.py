#!/usr/bin/env python3
"""
Decentralised World - generator for a Victoria 3 mod.

Reads the vanilla game files and writes the mod files.

Usage:
    python3 generate_decentralised_world.py <path to Victoria 3/game> <path to mod folder>

Countries come in three kinds (starting tech and laws for each are in class_setup.py):
  * decentralised - culture-based states, one per culture (DS01, DS02, ...), the only countries
    on the map at game start: all land goes to the decentralised tag of each state's majority
    culture (or, in split states, to sections; see state_splits.py).
  * recognised and unrecognised - centralised states, placed by the player (as an observer) from the
    spawn panel: POTENTIAL_NATIONS with their own borders, or SINGLES on one province, with their
    kind's tech, their laws, Frontier Colonisation and the colonisation bonuses (unrecognised ones
    colonise twice as fast); singles also claim their homelands, potential nations only their own
    historical claims.
Starting diplomacy, treaties, power blocs, armies, lobbies, historical trade, vanilla claims
and the 1836 historical situation (starting journals, events, radicals, debts...) are wiped.
"""
import os, re, sys, glob, colorsys, hashlib, collections, shutil, heapq, math

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from class_setup import (KINDS, SINGLE_LAWS, SINGLE_REPUBLICS, SINGLE_SLAVERY_FROM_VANILLA,   # noqa: E402
                         SLAVERY_OVERRIDES, POTENTIAL_NATIONS, SINGLES)
from state_splits import STATE_SPLITS, SPLIT_CULTURE_ORDER, SPLIT_CAPITALS   # noqa: E402

# ----------------------------------------------------------------- settings
DS_PREFIX = "DS"
DS_DIGITS = 2                     # DS01 ... DS99, DS100 ...
DS_TIER = "principality"
# decentralised tag names are the plural of the culture name ('Norwegians'); fix odd plurals here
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
# unrecognised nations colonise this many times as fast as recognised ones: their charter has
# this times the creation factor, and a speed bonus giving this times the recognised speed
UNRECOGNISED_COLONY_FACTOR = 2
# Define overrides (NPops). Vanilla slows a colony by 1/(1 + 0.25 per 100k people in the
# colonising + colonised states), which stalls colonies in populous Europe/Asia, and a
# one-province country only ever gets the minimum base growth.
COLONY_MIN_BASE_GROWTH = 0.01     # vanilla MIN_BASE_COLONIAL_GROWTH = 0.005
COLONY_POP_MALUS = 0.05           # vanilla COLONY_SPEED_MALUS_PER_POPULATION_INCREMENT = 0.25
COLONY_MAX_GROWTH = 0.04          # vanilla MAX_COLONIAL_GROWTH = 0.02 (per colony per day)
COLONIAL_AFFAIRS_COST_MULT = -1.0 # placed nations pay no bureaucracy for the Colonial Affairs institution
# "Embrace Prosperity" decision (placed nations and countries they release): a one-off boost that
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
GOV_ADMIN_LEVEL = 1               # admin building for placed nations whose kind has Bureaucracy
# statements stripped from vanilla global history to remove the 1836 historical situation
HISTORY_GLOBAL_DROP = ("add_journal_entry", "add_contextless_journal_entry", "trigger_event",
                       "add_radicals", "add_radicals_in_state", "add_treasury", "add_modifier",
                       "add_involvement", "create_bidirectional_truce")
# tags swapped for another tag everywhere in vanilla history (land, pops, characters...), e.g.
# {"GBR": "ENG"} to play Britain as England (the user went back to vanilla's GBR)
TAG_REPLACEMENTS = {}
MOD_NAME = "Decentralised World"
SUPPORTED_VERSION = "1.15.*"
# -------------------------------------------------------------------------

GAME, MOD = sys.argv[1], sys.argv[2]
C = os.path.join(GAME, "common")
H = os.path.join(C, "history")
BOM = "﻿"

# common/, events/, gui/ and localization/ are fully generated: clear them so removed outputs don't linger
for _d in ("common", "events", "gui", "localization"):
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


defs = {}
for f in sorted(glob.glob(os.path.join(C, "country_definitions", "*.txt"))):
    for k, b in blocks(strip_comments(read(f))):
        st = dict(statements(b))
        cu = re.search(r"cultures\s*=\s*\{([^}]*)\}", b)
        defs[k] = dict(type=st.get("country_type"), capital=st.get("capital"), tier=st.get("tier"),
                       religion=st.get("religion"), color=parse_color(b),
                       cultures=cu.group(1).split() if cu else [])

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

# ---------------------------------------------------------------- land at game start
# every province goes to "@DS", the state's decentralised tag (resolved below)
new_owners = {}      # state -> OrderedDict(tag -> [provs])
for s, v in states.items():
    no = collections.OrderedDict()
    rest = list(dict.fromkeys(p for o in v["owners"] for p in o["provs"]))
    if rest:
        no["@DS"] = rest
    new_owners[s] = no

# ---------------------------------------------------------------- decentralised tags: one per culture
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
creation = {}        # tag -> dict(provinces, states, culture_states) from country_creation
for f in glob.glob(os.path.join(C, "country_creation", "*.txt")):
    for k, b in blocks(strip_comments(read(f))):
        pv = re.search(r"\bprovinces\s*=\s*\{([^}]*)\}", b)
        sl = re.search(r"\bstates\s*=\s*\{([^}]*)\}", b)
        if pv:
            releasable_provs[k] = [norm(x) for x in pv.group(1).split()]
        creation[k] = dict(provinces=releasable_provs.get(k, []), states=sl.group(1).split() if sl else [],
                           culture_states=bool(re.search(r"use_culture_states\s*=\s*yes", b)))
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
    assert s in ds_sections, "state_splits.py: %s is not a decentralised state" % s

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
    """[(decentralised tag, share)] that a state's pops of this culture go to. In a split state a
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

# ---------------------------------------------------------------- claims (singles, added on spawn)
# Potential nations get only their entry's "claims". Singles claim their capital state, plus:
#  - culture-state releasables (no defined state list) and unions (major formables): every
#    homeland state of every primary culture;
#  - formables with a defined state list (e.g. England): those states.
def homeland_states(t):
    cults = set(defs[t]["cultures"])
    return [s for s, v in states.items() if cults & set(v["homeland"])]


def claim_targets(t, capital):
    """(the states tag t claims when it spawns, how they were chosen)"""
    fm = formation.get(t)
    if fm and fm["states"] and not fm["major"]:
        targets, basis = fm["states"], "defined formation states"
    else:
        targets, basis = homeland_states(t), "homelands of " + ", ".join(defs[t]["cultures"])
    return sorted(s for s in set(targets) | {capital} if s in states), basis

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
# All vanilla starting buildings are wiped. Placed nations get an admin building when they spawn
# (if their kind has Bureaucracy).
for f in sorted(glob.glob(os.path.join(H, "buildings", "*.txt"))):
    write("common/history/buildings/" + os.path.basename(f), "BUILDINGS = {\n}\n")

# ---------------------------------------------------------------- decentralised definitions and flags
def color_for(tag):
    h = int(hashlib.md5(tag.encode()).hexdigest()[:8], 16)
    r, g, b = colorsys.hsv_to_rgb((h % 360) / 360.0, 0.35 + (h >> 9) % 35 / 100.0, 0.55 + (h >> 17) % 35 / 100.0)
    return "%d %d %d" % (r * 255, g * 255, b * 255)


culture_rgb, culture_religion = {}, {}
for f in glob.glob(os.path.join(C, "cultures", "*.txt")):
    for k, b in blocks(strip_comments(read(f))):
        c = parse_color(b)
        if c:
            culture_rgb[k] = c
        rl = re.search(r"\breligion\s*=\s*(\w+)", b)
        if rl:
            culture_religion[k] = rl.group(1)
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
write("common/country_definitions/zz_dw_ds_countries.txt", "\n".join(defs_out))
write("common/coat_of_arms/coat_of_arms/zz_dw_ds_flags.txt", "\n".join(coa_out))

# ---------------------------------------------------------------- country history
# Vanilla country history is wiped; every country's tech, laws, effects and tax come from
# class_setup.py. Placed nations also always get Colonization, Frontier Colonization and a charter.
for f in glob.glob(os.path.join(H, "countries", "*.txt")):
    write("common/history/countries/" + os.path.basename(f), "COUNTRIES = {\n}\n")
CHARTER = {"recognised": "dw_frontier_charter", "unrecognised": "dw_frontier_charter_unrecognised"}
COUNTRY_TYPE = {"recognised": "recognized", "unrecognised": "unrecognized"}

# technologies and laws: what each law needs, so placed nations always get the technology their laws
# require (and every prerequisite of it)
tech_prereqs = {}                                 # tech -> its prerequisite techs (all needed)
for f in glob.glob(os.path.join(C, "technology", "technologies", "*.txt")):
    for k, b in blocks(strip_comments(read(f))):
        u = re.search(r"\bunlocking_technologies\s*=\s*\{([^}]*)\}", b)
        tech_prereqs[k] = u.group(1).split() if u else []
law_techs, law_needs, law_grp = {}, {}, {}       # law -> techs unlocking it / laws one of which it needs / group
for f in glob.glob(os.path.join(C, "laws", "*.txt")):
    for k, b in blocks(strip_comments(read(f))):
        u = re.search(r"\bunlocking_technologies\s*=\s*\{([^}]*)\}", b)
        ul = re.search(r"\bunlocking_laws\s*=\s*\{([^}]*)\}", b)
        gm = re.search(r"\bgroup\s*=\s*(\w+)", b)
        law_techs[k] = u.group(1).split() if u else []
        law_needs[k] = ul.group(1).split() if ul else []
        law_grp[k] = gm.group(1) if gm else None
# a law that needs a law of its own group (legacy slavery from slave trade) only says what it can be
# enacted from; only needs in other groups (subjecthood needs a monarchy) must hold alongside it
law_needs = {k: [n for n in v if law_grp.get(n) != law_grp[k]] for k, v in law_needs.items()}


def with_prereqs(techs):
    out, todo = [], list(techs)
    while todo:
        x = todo.pop(0)
        if x not in out:
            assert x in tech_prereqs, "unknown technology %s" % x
            out.append(x)
            todo += tech_prereqs[x]
    return out


def check_laws(who, laws):
    for l in laws:
        assert l in law_techs, "%s: %s is not a law" % (who, l)
        assert not law_needs[l] or set(law_needs[l]) & set(laws), \
            "%s: %s needs one of %s" % (who, l, ", ".join(law_needs[l]))


def kind_lines(kind, setup=None):
    """Effect lines giving a country its kind's technology, its laws, effects and tax level.
    setup (recognised/unrecognised only): a dict with "laws" and optionally "tax_level" and
    "technologies" (instead of the kind's list), e.g. a POTENTIAL_NATIONS entry. A placed nation
    also gets the technology its laws need, with every prerequisite, and its kind's country type."""
    c = KINDS[kind]
    placed = kind != "decentralised"
    techs = list((setup or {}).get("technologies") or c["technologies"])
    laws = list(setup["laws"] if placed else c["laws"])
    if placed:
        laws = [l for l in laws if l not in ("law_colonial_resettlement", "law_colonial_exploitation",
                                             "law_no_colonial_affairs")]
        if "law_frontier_colonization" not in laws:
            laws.append("law_frontier_colonization")
        # the first technology unlocking each law, unless one of them is already there
        techs += [law_techs[l][0] for l in laws if law_techs.get(l) and not set(law_techs[l]) & set(techs)]
        techs = with_prereqs(techs)
    lines = (["set_country_type = %s" % COUNTRY_TYPE[kind]] if placed else []) + \
        ["add_technology_researched = %s" % x for x in techs]
    lines += ["activate_law = law_type:%s" % l for l in laws]
    lines += ["%s = yes" % e for e in c["effects"]]
    tax = setup.get("tax_level", c.get("tax_level")) if placed else c.get("tax_level")
    if tax:
        lines.append("set_tax_level = %s" % tax)
    if placed:
        lines.append("add_modifier = { name = %s }" % CHARTER[kind])
        lines.append("set_variable = dw_centralised")   # unlocks the dw decisions; passed on to released countries
    return lines


def kind_block(t, kind):
    return "\tc:%s ?= {\n%s\n\t}" % (t, "\n".join("\t\t" + l for l in kind_lines(kind)))


out = ["COUNTRIES = {"]
out += [kind_block(t, "decentralised") for t in ds_tags]
out.append("}")
write("common/history/countries/zz_dw_setup.txt", "\n".join(out) + "\n")

out = ["POPULATION = {"]
for t in ds_tags:
    out.append("\tc:%s ?= {\n\t\teffect_starting_pop_wealth_low = yes\n\t\teffect_starting_pop_literacy_baseline = yes\n\t}" % t)
out.append("}")
write("common/history/population/zz_dw_ds_population.txt", "\n".join(out) + "\n")

# the Frontier Charter: recognised nations get dw_frontier_charter; unrecognised ones get a charter
# that colonises UNRECOGNISED_COLONY_FACTOR times as fast (that many times the creation factor, and
# a speed bonus making 1 + mult that many times the recognised 1 + mult)
_charter = ("%s = {\n\ticon = gfx/interface/icons/timed_modifier_icons/modifier_flag_positive.dds\n"
            "\tstate_colony_growth_creation_factor = %s\n\tstate_colony_growth_speed_mult = %s\n"
            "\tcountry_institution_cost_institution_colonial_affairs_mult = %s\n}\n")
write("common/static_modifiers/zz_dw_static_modifiers.txt",
      _charter % (CHARTER["recognised"], COLONY_CREATION_FACTOR, COLONY_SPEED_MULT, COLONIAL_AFFAIRS_COST_MULT)
      + _charter % (CHARTER["unrecognised"], round(COLONY_CREATION_FACTOR * UNRECOGNISED_COLONY_FACTOR, 3),
                    round((1 + COLONY_SPEED_MULT) * UNRECOGNISED_COLONY_FACTOR - 1, 3), COLONIAL_AFFAIRS_COST_MULT))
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
# A country released by a placed (recognised or unrecognised) country, or one descended from it,
# gets the dw decisions and, if the releaser has one, its Frontier Charter. It starts with its own
# unused decisions.
dw_on_country_released = {
	effect = {
		if = {
			limit = { has_variable = dw_centralised }
			scope:target ?= { set_variable = dw_centralised }
		}
""" + "".join("""		if = {
			limit = {
				has_modifier = %(m)s
				scope:target ?= { NOT = { has_modifier = %(m)s } }
			}
			scope:target ?= { add_modifier = { name = %(m)s } }
		}
""" % dict(m=m) for m in CHARTER.values()) + """	}
}

""" + "\n".join(step) + "\n")

# ---------------------------------------------------------------- placing nations (the spawn panel, below)
prov_state = {p: s for s, r in regions.items() for p in r["provinces"]}


def create_on_province(tag, cap_p, on_lines):
    """Effect lines creating `tag` on province cap_p; on_lines run with it as scope:dw_spawned.
    This works in an event, but not run directly from a scripted GUI ("Cannot create country without
    states or provinces"), so the panel fires an event."""
    return ["create_country = {", "\ttag = %s" % tag, "\tprovince = p:%s" % cap_p, "\ton_created = {"] + \
        ["\t\tsave_scope_as = dw_spawned"] + ["\t\t" + l for l in on_lines] + ["\t}", "}"]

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
        ' dw_frontier_charter_desc: "Our people have been granted broad licence to settle the lands beyond our borders."',
        ' dw_frontier_charter_unrecognised: "Frontier Charter"',
        ' dw_frontier_charter_unrecognised_desc: "Outside the European order and its rules, our settlers push into the lands beyond our borders twice as fast."']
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
loc += [' dw_prosperity_%d: "Prosperity (Year %d)"' % (n, n) for n in range(1, PROSPERITY_YEARS + 1)]
loc += [' dw_prosperity_%d_desc: "A boom of settlement and wealth, fading with each passing year."' % n for n in range(1, PROSPERITY_YEARS + 1)]
write("localization/english/dw_l_english.yml", "\n".join(loc) + "\n")

# ---------------------------------------------------------------- the spawn panel
# A button under the Ledger opens a panel with three tabs: Recognised and Unrecognised
# (POTENTIAL_NATIONS in class_setup.py, by kind) and Singles (SINGLES). Clicking a row runs that
# entry's scripted GUI, which fires a hidden event that creates the tag on its capital province and
# gives it the rest of its territory, whoever holds it (singles get just the one province). The GUI
# cannot sort a hand-made list, so each tab gets one pre-sorted copy of its rows per sort and
# direction, and the sort buttons choose which is shown.
vanilla_owned = collections.defaultdict(list)     # vanilla tag -> provinces held in 1836
for (s, tg), ps in vanilla_1836.items():
    vanilla_owned[tg] += ps
law_group = {}                                    # law -> its law group, for the tooltips' government
for f in glob.glob(os.path.join(C, "laws", "*.txt")):
    for k, b in blocks(strip_comments(read(f))):
        gm = re.search(r"\bgroup\s*=\s*(\w+)", b)
        if gm:
            law_group[k] = gm.group(1)
GOVERNANCE_LAWS = set(l for l, g in law_group.items() if g == "lawgroup_governance_principles")
POWER_LAWS = set(l for l, g in law_group.items() if g == "lawgroup_distribution_of_power")
assert GOVERNANCE_LAWS and POWER_LAWS, "law groups not found in common/laws"


def loc_text(key):
    """vanilla English text of a loc key, with $references$ resolved (for sorting)"""
    v = vanilla_loc.get(key, key)
    return re.sub(r"\$(\w+)\$", lambda m: vanilla_loc.get(m.group(1), m.group(1)), v)


# Singles' laws: SINGLE_LAWS by kind, with SINGLE_REPUBLICS' republic law instead of the governance
# law, and the slavery law from SLAVERY_OVERRIDES, else (SINGLE_SLAVERY_FROM_VANILLA) the tag's
# vanilla 1836 slavery law, else the law set's.
SLAVERY_LAWS = set(l for l, g in law_group.items() if g == "lawgroup_slavery")
vanilla_slavery = {}                              # tag -> its vanilla 1836 slavery law
for f in glob.glob(os.path.join(H, "countries", "*.txt")):
    src = strip_comments(read(f))
    heads = list(re.finditer(r"\bc:(\w+)\s*\??=\s*\{", src))
    for i, m in enumerate(heads):
        body = src[m.end():heads[i + 1].start() if i + 1 < len(heads) else len(src)]
        sl = [l for l in re.findall(r"law_type:(\w+)", body) if l in SLAVERY_LAWS]
        if sl:
            vanilla_slavery[m.group(1)] = sl[0]
for _t, _l in list(SINGLE_REPUBLICS.items()) + list(SLAVERY_OVERRIDES.items()):
    assert _l in law_group, "class_setup.py: %s for %s is not a law" % (_l, _t)


def single_setup(tag, kind):
    s = SINGLE_LAWS[kind]
    laws = list(s["laws"])
    if tag in SINGLE_REPUBLICS:
        laws = [l for l in laws if l not in GOVERNANCE_LAWS] + [SINGLE_REPUBLICS[tag]]
        # subjecthood needs a monarchy: an unrecognised republic gets the recognised set's law instead
        laws = ["law_national_supremacy" if l == "law_subjecthood" else l for l in laws]
    slavery = SLAVERY_OVERRIDES.get(tag) or (SINGLE_SLAVERY_FROM_VANILLA and vanilla_slavery.get(tag))
    if slavery:
        laws = [l for l in laws if l not in SLAVERY_LAWS] + [slavery]
    return dict(s, laws=laws)


def single_province(v):
    """A single's one province: the given "province", else its own 1836 province in its capital state
    ("capital_state" or the vanilla capital), city hub first, else that state's first hub."""
    if v.get("province"):
        return [norm(v["province"])]
    s = v.get("capital_state") or defs[v["tag"]]["capital"]
    assert s in regions, "%s: capital state %s does not exist" % (v["id"], s)
    mine = vanilla_owned.get(v["tag"], [])
    cands = list(dict.fromkeys(regions[s]["hubs"] + regions[s]["provinces"]))
    return [next((p for p in cands if p in mine), cands[0])]


def territory(v):
    """The provinces a panel entry is given, in order."""
    spec, provs = v["territory"], []
    if spec.get("vanilla_1836"):
        assert spec["vanilla_1836"] in vanilla_owned, "%s: %s held no land in 1836" % (v["id"], spec["vanilla_1836"])
        provs += vanilla_owned[spec["vanilla_1836"]]
    if spec.get("releasable"):
        r = spec["releasable"]
        cr, fm = creation.get(r), formation.get(r)
        if cr and cr["provinces"]:
            provs += cr["provinces"]
        elif cr and cr["states"]:
            provs += [p for s in cr["states"] for p in regions[s]["provinces"]]
        elif not cr and fm and fm["states"]:
            provs += [p for s in fm["states"] for p in regions[s]["provinces"]]
        else:                                   # culture-state releasables and unions
            provs += [p for s in homeland_states(r) for p in regions[s]["provinces"]]
    for s in spec.get("states", []):
        assert s in regions, "%s: no state %s" % (v["id"], s)
        provs += regions[s]["provinces"]
    for s, cus in spec.get("sections", {}).items():    # cultures' sections of a split state
        for cu in ([cus] if isinstance(cus, str) else cus):
            assert cu in ds_sections.get(s, {}), "%s: %s has no %s section" % (v["id"], s, cu)
            provs += ds_sections[s][cu]
    provs += [norm(p) for p in spec.get("provinces", [])]
    drop = set(norm(p) for p in spec.get("exclude_provinces", []))
    drop |= set(p for s in spec.get("exclude_states", []) for p in regions[s]["provinces"])
    provs = [p for p in dict.fromkeys(provs) if p not in drop]
    assert provs, "%s has no territory" % v["id"]
    bad = [p for p in provs if p not in prov_state]
    assert not bad, "%s: provinces in no state: %s" % (v["id"], bad)
    return provs


panel_rows = collections.OrderedDict()     # id -> row data
for group, entries in (("potential", POTENTIAL_NATIONS), ("single", SINGLES)):
    for v in entries:
        vid, tag, kind = v["id"], v["tag"], v.get("kind")
        assert re.match(r"^\w+$", vid) and vid not in panel_rows, "panel id %r is bad or used twice" % vid
        assert tag in defs, "%s: %s is not a vanilla tag" % (vid, tag)
        if group == "single" and not kind:      # singles are what vanilla makes them (country_type)
            kind = "recognised" if defs[tag]["type"] in ("recognized", "colonial") else "unrecognised"
        assert kind in ("recognised", "unrecognised"), "%s: kind must be recognised or unrecognised" % vid
        assert v.get("subtitle") or group == "single", "%s: give a subtitle" % vid   # singles show their state
        tab = {"recognised": "rec", "unrecognised": "unrec"}[kind] if group == "potential" else "single"
        setup = single_setup(tag, kind) if group == "single" else v
        assert setup.get("laws"), "%s: give its laws" % vid
        check_laws(vid, setup["laws"])
        if v.get("overlord"):
            assert v["overlord"] in defs, "%s: overlord %s is not a vanilla tag" % (vid, v["overlord"])
        provs = single_province(v) if group == "single" else territory(v)
        by_state = collections.OrderedDict()
        for p in provs:
            by_state.setdefault(prov_state[p], []).append(p)
        cap = v.get("capital_state") or defs[tag]["capital"]
        if cap not in by_state:
            assert not v.get("capital_state"), "%s: capital_state %s is outside its territory" % (vid, cap)
            cap = max(by_state, key=lambda s: len(by_state[s]))
        cap_p = next(p for p in regions[cap]["hubs"] + by_state[cap] if p in by_state[cap])
        if v.get("capital_province"):           # e.g. Venice instead of its state's city hub, Verona
            cap_p = norm(v["capital_province"])
            assert cap_p in by_state[cap], "%s: capital_province is not in its capital state" % vid
        cults = v.get("cultures") or defs[tag]["cultures"]      # "cultures": its own primary cultures
        bad = [c for c in cults + [v.get("ruler_culture") or cults[0]] if c not in culture_religion]
        assert not bad, "%s: no such culture %s" % (vid, bad)
        rel = v.get("religion") or defs[tag]["religion"] or (culture_religion.get(cults[0]) if cults else None)
        if v.get("formed_from"):
            assert v["formed_from"] in defs, "%s: formed_from %s is not a vanilla tag" % (vid, v["formed_from"])
        pop = sum(sum(state_culture_pops[s].values()) * len(ps) / len(regions[s]["provinces"])
                  for s, ps in by_state.items())
        panel_rows[vid] = dict(
            tab=tab, group=group, v=v, tag=tag, kind=kind, setup=setup, provs=provs, by_state=by_state,
            cap=cap, cap_p=cap_p, cults=cults, rel=rel, pop=pop, rgb=defs[tag]["color"] or color_for(tag),
            # singles claim their capital and homelands; potential nations only their own historical
            # claims ("claims": [state, ...])
            claims=claim_targets(tag, cap)[0] if group == "single" else sorted(v.get("claims", [])))
        bad = [s for s in panel_rows[vid]["claims"] if s not in states]
        assert not bad, "%s: no such claimed state %s" % (vid, bad)

# the scripted GUIs behind the rows, scoped to the played or observed country: shown and valid while
# the tag does not exist. A click fires a hidden event (dw_panel.N) that does the spawn, as
# create_country fails when run from a scripted GUI. A spawn takes its whole territory, whoever holds it.
sgui, panel_events = [], ["namespace = dw_panel", ""]
for vid, e in panel_rows.items():
    on = kind_lines(e["kind"], e["setup"])
    if "tech_bureaucracy" in KINDS[e["kind"]]["technologies"]:
        on.append("capital = { create_building = { building = building_government_administration level = %d } }"
                  % GOV_ADMIN_LEVEL)
    on += ["s:%s = { add_claim = scope:dw_spawned }" % s for s in e["claims"]]
    on += ["set_variable = %s" % x for x in e["v"].get("variables", [])]   # e.g. for a dynamic name
    src = e["v"].get("formed_from")
    if src:      # spawned as that tag, then changed to its own, for names testing was_formed_from
        on.insert(0, "change_tag = %s" % e["tag"])
    if e["v"].get("religion"):          # its own state religion, e.g. Nuristan's Sunni Islam
        on.append("set_state_religion = rel:%s" % e["v"]["religion"])
    if e["v"].get("cultures") or src:   # its own primary cultures (or its tag's, if spawned as another)
        own = defs[src or e["tag"]]["cultures"]
        on += ["add_primary_culture = cu:%s" % c for c in e["cults"] if c not in own]
        on += ["remove_primary_culture = cu:%s" % c for c in own if c not in e["cults"]]
    if e["v"].get("ruler_culture"):     # a new ruler of that culture, e.g. Majapahit's Javan king
        on.append("create_character = { ruler = yes culture = cu:%s }" % e["v"]["ruler_culture"])
    if e["group"] == "potential":     # which entry placed it, e.g. dw_nation_azb_commune, for AI tuning
        on.append("set_variable = dw_nation_%s" % vid.lower())
    for s, ps in e["by_state"].items():
        ps = [p for p in ps if p != e["cap_p"]]
        if ps:
            on.append("s:%s = { set_owner_of_provinces = { country = scope:dw_spawned provinces = { %s } } }"
                      % (s, " ".join(ps)))
    # "overlord": placed only while that tag exists, and made its subject ("subject_type", default
    # protectorate) when created
    ov = e["v"].get("overlord")
    need = "\n\t\texists = c:%s" % ov if ov else ""
    if src:
        need += "\n\t\tNOT = { exists = c:%s }" % src
    if ov:
        on.append("c:%s = { create_diplomatic_pact = { country = scope:dw_spawned type = %s } }"
                  % (ov, e["v"].get("subject_type", "protectorate")))
    e["event"] = "dw_panel.%d" % (len(sgui) + 1)
    sgui.append("""dw_spawn_%s = {
	scope = country
	is_shown = {
		NOT = { exists = c:%s }
	}
	is_valid = {
		NOT = { exists = c:%s }%s
	}
	effect = {
		trigger_event = { id = %s }
	}
}
""" % (vid, e["tag"], e["tag"], need, e["event"]))
    panel_events.append("""%s = {
	type = country_event
	hidden = yes
	immediate = {
		if = {
			limit = {
				NOT = { exists = c:%s }%s
			}
%s
		}
	}
}
""" % (e["event"], e["tag"], need.replace("\n\t\t", "\n\t\t\t\t"),
       "\n".join("\t\t\t" + l for l in create_on_province(src or e["tag"], e["cap_p"], on))))
write("common/scripted_guis/zz_dw_spawn_sguis.txt", "\n".join(sgui))
write("events/dw_panel_spawn_events.txt", "\n".join(panel_events))

# The panel is a vanilla side panel: a default_block_window (block_windows.gui: vanilla's width,
# header, back and close buttons, frame and animations) placed among the vanilla panels in
# ingame_hud.gui's panel row. Rows look like the Ledger's country entries: flag (with vanilla's
# cloth overlay and dark rank frame), name in bold with its subtitle under it, and the state count on
# the right. The tooltip has the rest.
ROW_W = 530                          # vanilla's @panel_width is 540
ROOT = "GetMetaPlayer.GetPlayedOrObservedCountry"
HAS_ROOT = ROOT + ".IsValid"
SG = "GetScriptedGui('dw_spawn_%s').%s( GuiScope.SetRoot( " + ROOT + ".MakeScope ).End )"
SORTS = [("name", "DW_COL_NAME", lambda e: e["v"]["name"].lower()),
         ("tag", "DW_COL_TAG", lambda e: e["tag"]),
         ("culture", "DW_COL_CULTURE", lambda e: ", ".join(loc_text(c) for c in e["cults"]).lower()),
         ("religion", "DW_COL_RELIGION", lambda e: loc_text(e["rel"] or "").lower())]
# vanilla's flag rank frame (gfx/interface/flag/flag_power_small.dds, 4 frames: unranked, minor,
# major, great power), drawn around a flag of w x h like vanilla's small_flag (48x32 -> 62x46)
FLAG_FRAME = ('button = {\n\t\t\t\t\ttexture = "gfx/interface/flag/flag_power_small.dds"\n'
              '\t\t\t\t\tsize = { %d %d }\n\t\t\t\t\tframesize = { 124 92 }\n\t\t\t\t\tframe = 0\n'
              '\t\t\t\t\tparentanchor = center\n\t\t\t\t\talwaystransparent = yes\n\t\t\t\t}')


def fmt_pop(n):
    return "%.1fM" % (n / 1e6) if n >= 1e6 else "%dk" % round(n / 1e3)


# A potential nation's tooltip shows the rank it would roughly have (vanilla ranks come from prestige,
# which a nation only has once it exists), estimated from the 1836 population of its land; an entry's
# "rank" (a common/country_ranks key) overrides it.
RANK_BY_POP = {"recognised": [(25e6, "great_power"), (8e6, "major_power"), (1e6, "minor_power"),
                              (0, "insignificant_power")],
               "unrecognised": [(25e6, "unrecognized_major_power"), (3e6, "unrecognized_regional_power"),
                                (0, "unrecognized_power")]}


def expected_rank(e):
    return e["v"].get("rank") or next(r for floor, r in RANK_BY_POP[e["kind"]] if e["pop"] >= floor)


gui_types, panel_loc, panel_no_flag = [], [], []
for vid, e in panel_rows.items():
    r, g, b = (int(x) / 255.0 for x in e["rgb"].split())
    # An observer's scripted GUI commands are ignored, so for observers the button runs the console
    # instead: the hidden event fired on the first few decentralised tags (in case some are gone);
    # the event ignores its target and checks again, so only the first one that exists places it.
    console = ";".join("event %s %s" % (e["event"], t) for t in ds_tags[:5])
    # The flag: the UI cannot draw a non-existent tag's flag, so _tools/render_flags.py draws each
    # entry's vanilla coat of arms into gfx/interface/dw_flags/<id>.dds; without one, a swatch of
    # the tag's map colour.
    flag_file = "gfx/interface/dw_flags/%s.dds" % vid
    if os.path.exists(os.path.join(MOD, flag_file)):
        flag = 'texture = "%s"\n\t\t\t\tusing = flag_overlay' % flag_file
    else:
        flag = 'texture = "gfx/interface/colors/white.dds"\n\t\t\t\tcolor = { %.3f %.3f %.3f 1 }' % (r, g, b)
        panel_no_flag.append(vid)
    # Observing nothing, there is no country to run the scripted GUI's checks for, so the row is
    # always clickable and cannot show "Placed"; the event does nothing if the tag exists.
    gui_types.append("""	type dw_row_%(id)s = widget {
		size = { %(w)d 56 }
		button = {
			using = clean_button
			size = { 100%% 100%% }
			visible = "[Not(GetMetaPlayer.IsObserver)]"
			enabled = "[%(valid)s]"
			onclick = "[%(exe)s]"
			tooltipwidget = {
				dw_tooltip_%(id)s = {}
			}
		}
		button = {
			using = clean_button
			size = { 100%% 100%% }
			visible = "[And(GetMetaPlayer.IsObserver, %(root)s)]"
			enabled = "[%(valid)s]"
			onclick = "[ExecuteConsoleCommands('%(console)s')]"
			tooltipwidget = {
				dw_tooltip_%(id)s = {}
			}
		}
		widget = {
			position = { 10 0 }
			parentanchor = vcenter
			size = { 57 38 }
			alwaystransparent = yes
			icon = {
				size = { 100%% 100%% }
				%(flag)s
				alwaystransparent = yes
			}
			%(frame_row)s
		}
		textbox = {
			position = { 80 6 }
			size = { 360 24 }
			align = nobaseline
			elide = right
			using = fontsize_large
			default_format = "#bold"
			alwaystransparent = yes
			text = "dw_pn_%(id)s"
		}
		textbox = {
			position = { 80 29 }
			size = { 360 20 }
			align = nobaseline
			elide = right
			%(sub_style)s
			alwaystransparent = yes
			text = "dw_pn_%(id)s_sub"
		}
		textbox = {
			position = { -12 6 }
			parentanchor = right
			size = { 80 24 }
			align = right|nobaseline
			using = fontsize_large
			default_format = "#bold"
			alwaystransparent = yes
			raw_text = "%(nstates)d"
			tooltip = "DW_STATES_TT"
		}
		widget = {
			position = { -12 29 }
			parentanchor = right
			size = { 80 20 }
			visible = "[%(root)s]"
			alwaystransparent = yes
			textbox = {
				size = { 100%% 100%% }
				align = right|nobaseline
				alwaystransparent = yes
				visible = "[Not(%(shown)s)]"
				text = "DW_STATUS_ON_MAP"
			}
		}
	}
""" % dict(id=vid, w=ROW_W, valid=SG % (vid, "IsValid"), exe=SG % (vid, "Execute"), shown=SG % (vid, "IsShown"),
           console=console, root=HAS_ROOT, flag=flag, nstates=len(e["by_state"]),
           frame_row=FLAG_FRAME % (74, 55),
           # singles show their state like the rank under a name in Diplomacy's Release Subject tab
           # (plain text); potential nations their subtitle, in the weak style
           sub_style="" if e["group"] == "single" else 'default_format = "#weak"'))
    # its tooltip, laid out like vanilla's country tooltip (FancyTooltipWidgetType): flag, name and tag
    # in a header tinted with its map colour; recognised or unrecognised, hoverable; government,
    # cultures, religion, capital, states and provinces (game concepts, hoverable); then a divider,
    # its subtitle and its description
    tt_flag = flag + "\n\t\t\t\t" + FLAG_FRAME % (62, 46)
    gui_types.append("""	type dw_tooltip_%(id)s = FancyTooltipWidgetType {
		blockoverride "name" {
			text = "dw_pn_%(id)s"
		}
		blockoverride "type" {
			text = "dw_pn_%(id)s_tag"
		}
		blockoverride "color" {
			color = { %(r).3f %(g).3f %(b).3f 1 }
		}
		blockoverride "icon_background_texture" {}
		blockoverride "icon_frame" {}
		blockoverride "tooltip_icon_position" {
			position = { 11 3 }
		}
		blockoverride "header_text_margin_left" {
			margin_left = 72
		}
		blockoverride "replace_icon" {
			icon = {
				size = { 48 32 }
				parentanchor = center
				%(flag)s
			}
		}
		blockoverride "tooltip_content_before" {%(before)s}
		blockoverride "text" {
			text = "dw_pn_%(id)s_tt"
		}
		blockoverride "tooltip_content_after" {%(after)s}
	}
""" % dict(id=vid, r=r, g=g, b=b, flag=tt_flag,
           # potential nations: their expected rank on top, and their subtitle and description below a
           # divider; singles: just the facts
           before="",
           after="" if e["group"] == "single" else """
			tooltip_divider = {}
			textbox = {
				autoresize = yes
				align = left|nobaseline
				using = fontsize_large
				default_format = "#bold"
				text = "dw_pn_%(id)s_sub"
			}
			textbox = {
				autoresize = yes
				multiline = yes
				maximumsize = { 400 -1 }
				margin_top = 4
				align = left|nobaseline
				text = "dw_pn_%(id)s_desc"
			}
		""" % dict(id=vid)))
    laws = e["setup"]["laws"]
    gov = next((l for l in laws if l in GOVERNANCE_LAWS), "law_monarchy")
    power = next((l for l in laws if l in POWER_LAWS), None)
    concept = lambda key, label: "[Concept('%s', '%s')]" % (key, label)    # a hoverable game concept
    panel_loc += [
        ' dw_pn_%s: "%s"' % (vid, e["v"]["name"]),
        ' dw_pn_%s_tag: "#regular_size;bold;white %s#!"' % (vid, e["tag"]),    # bigger, bold and light
        ' dw_pn_%s_sub: "%s"' % (vid, "$%s$" % e["cap"] if e["group"] == "single"      # singles: their state
                                     else e["v"]["subtitle"].replace('"', "'")),
        ' dw_pn_%s_desc: "%s"' % (vid, e["v"].get("description", "").replace('"', "'")),
        # laws, cultures, religion (with its icon) and capital as the game's own objects, so each is
        # hoverable like in vanilla tooltips; "Government" shows its governance law with its
        # distribution of power law in brackets (the game picks the government type, e.g.
        # Kaiserreich, from these and more)
        ' dw_pn_%s_tt: "%s%s: #v %s#!%s\\n%s: #v %s#!\\n%s: #v %s#!\\n%s: #v %s#!\\n%s: #v %d#!\\n%s: #v %d#!%s"'
        % (vid,
           # potential nations' expected rank on top, written like vanilla's country tooltip
           "" if e["group"] == "single" else "[concept_rank]: #variable $%s$#!\\n\\n" % expected_rank(e),
           concept("concept_government_type", "Government"), "[GetLawType('%s').GetName]" % gov,
           " (#v [GetLawType('%s').GetName]#!)" % power if power else "",
           concept("concept_culture", "Cultures"), ", ".join("[GetCulture('%s').GetName]" % c for c in e["cults"]),
           concept("concept_religion", "Religion"), "[GetReligion('%s').GetName]" % e["rel"] if e["rel"] else "-",
           concept("concept_capital_state", "Capital"), "[GetStateRegion('%s').GetName]" % e["cap"],
           concept("concept_state", "States"), len(e["by_state"]),
           concept("concept_province", "Provinces"), len(e["provs"]),
           ("\\n\\n#r Needs $%s$ on the map#!, and becomes its %s." % (
               e["v"]["overlord"], concept("concept_subject", e["v"].get("subject_type", "protectorate").replace("_", " "))))
           if e["v"].get("overlord") else ""),
    ]


def sort_var_is(var, val, default):
    c = "GetVariableSystem.HasValue('%s', '%s')" % (var, val)
    return "Or(%s, Not(GetVariableSystem.Exists('%s')))" % (c, var) if default else c


# tabs: Recognised (recognised POTENTIAL_NATIONS, the default), Unrecognised and Singles
TABS = [("rec", "DW_TAB_RECOGNISED"), ("unrec", "DW_TAB_UNRECOGNISED"), ("single", "DW_TAB_SINGLES")]


def tab_visible(t):
    if t == TABS[0][0]:
        return "Not(Or(%s))" % ", ".join("GetVariableSystem.HasValue('dw_spawn_tab', '%s')" % o for o, _ in TABS[1:])
    return "GetVariableSystem.HasValue('dw_spawn_tab', '%s')" % t


def sort_header(tab):
    """One line of sort buttons (SORTS); clicking the shown one again reverses it."""
    var, cells = "dw_%s_sort" % tab, []
    for key, label, keyf in SORTS:
        asc, desc = "%s_asc" % key, "%s_desc" % key
        on_asc = sort_var_is(var, asc, key == "name")
        sel = "Or(%s, GetVariableSystem.HasValue('%s', '%s'))" % (on_asc, var, desc)
        btn = ('\t\t\t\t\t\tsort_button = {\n\t\t\t\t\t\t\tsize = { 100%% 100%% }\n\t\t\t\t\t\t\ttext = "%s"\n'
               '\t\t\t\t\t\t\tvisible = "[%s]"\n\t\t\t\t\t\t\tonclick = "[GetVariableSystem.Set( \'%s\', \'%s\' )]"\n'
               '\t\t\t\t\t\t\tblockoverride "selected_visibility" {\n\t\t\t\t\t\t\t\tvisible = "[%s]"\n\t\t\t\t\t\t\t}\n\t\t\t\t\t\t}')
        cells.append("\t\t\t\t\twidget = {\n\t\t\t\t\t\tsize = { 100 30 }\n%s\n%s\n\t\t\t\t\t}" % (
            btn % (label, on_asc, var, desc, sel), btn % (label, "Not(%s)" % on_asc, var, asc, sel)))
    return """			hbox = {
				visible = "[%s]"
				layoutpolicy_horizontal = expanding
				margin = { 4 4 }
				margin_left = 22
				spacing = 2
				textbox = {
					size = { 60 30 }
					align = left|nobaseline
					text = "DW_SORT_BY"
				}
				widget = { size = { 10 30 } }
%s
				expand = {}
			}""" % (tab_visible(tab), "\n".join(cells))


def tab_lists(tab):
    """The pre-sorted row lists of one tab; the sort header picks which is shown."""
    var, rows = "dw_%s_sort" % tab, [e for e in panel_rows.items() if e[1]["tab"] == tab]
    lists = []
    for key, label, keyf in SORTS:
        for d in ("asc", "desc"):
            order = sorted(rows, key=lambda kv: kv[1]["v"]["name"].lower())
            order = sorted(order, key=lambda kv: keyf(kv[1]), reverse=(d == "desc"))
            lists.append("\t\t\t\t\tflowcontainer = {\n\t\t\t\t\t\tdirection = vertical\n\t\t\t\t\t\tvisible = \"[%s]\"\n\t\t\t\t\t\tspacing = 2\n%s\n\t\t\t\t\t}" % (
                sort_var_is(var, "%s_%s" % (key, d), key == "name" and d == "asc"),
                "\n".join("\t\t\t\t\t\tdw_row_%s = {}" % vid for vid, _ in order)))
    if not rows:
        lists.append('\t\t\t\t\ttextbox = {\n\t\t\t\t\t\tsize = { 500 40 }\n\t\t\t\t\t\talign = hcenter|nobaseline\n'
                     '\t\t\t\t\t\ttext = "DW_EMPTY_LIST"\n\t\t\t\t\t}')
    # observing no country, rows cannot be placed (no scope for the scripted GUI or the console
    # event's checks), so the tab shows a note instead
    # flowcontainers, not vboxes: a vbox kept room for its hidden sort orders and centred the shown
    # one in it, leaving big gaps above and below the rows
    return """				flowcontainer = {
					direction = vertical
					visible = "[And(%s, %s)]"
					ignoreinvisible = yes
%s
				}""" % (tab_visible(tab), HAS_ROOT, "\n".join(lists))


tabs = []
for n, (t, label) in enumerate(TABS):
    pos = ("first", "second", "third")[n]
    tabs.append("""				blockoverride "%(p)s_button" {
					text = "%(l)s"
				}
				blockoverride "%(p)s_button_tooltip" {
					tooltip = "%(l)s_TT"
				}
				blockoverride "%(p)s_button_click" {
					onclick = "[GetVariableSystem.Set( 'dw_spawn_tab', '%(t)s' )]"
				}
				blockoverride "%(p)s_button_visibility" {
					visible = "[%(v)s]"
				}
				blockoverride "%(p)s_button_visibility_checked" {
					visible = "[Not(%(v)s)]"
				}
				blockoverride "%(p)s_button_selected" {
					text = "%(l)s"
				}""" % dict(p=pos, l=label, t=t, v=tab_visible(t)))

# Shown while its variable is set and no vanilla side panel or Ledger is open; when one opens, ours
# hides and its _hide state clears the variable, so it stays closed, as vanilla panels replace each other.
PANEL_SHOWN = ("And(GetVariableSystem.Exists('dw_spawn_panel'), "
               "Not(Or(InformationPanelBar.IsAnyPanelOpen, MapListPanelManager.IsVisible)))")
write("gui/dw_spawn_panel.gui", """# Generated by _tools/generate_decentralised_world.py: the spawn panel opened by the button under the
# Ledger, a vanilla side panel (default_block_window) placed in ingame_hud.gui's panel row.
types dw_spawn_panel_types {
%(types)s

	type dw_spawn_panel = default_block_window {
		name = "dw_spawn_panel"
		visible = "[%(shown)s]"

		blockoverride "animation_state_block" {
			state = {
				name = _show
				start_sound = {
					soundeffect = "event:/SFX/UI/SideBar/diplomacy"
				}
			}
			state = {
				name = _hide
				on_start = "[GetVariableSystem.Clear( 'dw_spawn_panel' )]"
				start_sound = {
					soundeffect = "event:/SFX/UI/SideBar/diplomacy_stop"
				}
			}
		}

		blockoverride "window_header_name" {
			text = "DW_SPAWN_PANEL_TITLE"
		}
		blockoverride "header_back_button" {
			onclick = "[GetVariableSystem.Clear( 'dw_spawn_panel' )]"
			onclick = "[InformationPanelBar.OpenPreviousPanel]"
			input_action = "back"
		}
		blockoverride "header_close_button" {
			onclick = "[GetVariableSystem.Clear( 'dw_spawn_panel' )]"
		}

		blockoverride "fixed_top" {
			tab_buttons = {
%(tabs)s
			}
%(heads)s
		}

		# vanilla's scroll area asks for its content's height, which with many rows is taller than the
		# screen; this one asks for none and takes the height left under the header, scrolling the rest
		blockoverride "entire_scrollarea" {
			scrollarea = {
				name = "default_block_window_scrollarea"
				size = { 554 0 }
				layoutpolicy_vertical = expanding
				layoutpolicy_horizontal = preferred
				scrollbarpolicy_horizontal = always_off
				scrollbar_vertical = {
					using = vertical_scrollbar
				}
				scrollwidget = {
					container = {
						name = "content_container"
						parentanchor = hcenter
						state = {
							name = show
							duration = 0.2
							alpha = 1
							using = Animation_Curve_Default
						}
						state = {
							name = hide
							duration = 0
							alpha = 0
						}
						flowcontainer = {
							direction = vertical
							ignoreinvisible = yes
							margin_top = 4
%(lists)s
							textbox = {
								visible = "[Not(%(root)s)]"
								size = { 500 60 }
								align = hcenter|nobaseline
								multiline = yes
								text = "DW_NO_COUNTRY"
							}
						}
					}
				}
			}
		}
	}
}
""" % dict(types="\n".join(gui_types), shown=PANEL_SHOWN, tabs="\n".join(tabs),
           heads="\n".join(sort_header(t) for t, _ in TABS), lists="\n".join(tab_lists(t) for t, _ in TABS),
           root=HAS_ROOT))

# the panel's place in the HUD: vanilla's ingame_hud.gui with it added after the Ledger panels
hud = read(os.path.join(GAME, "gui", "ingame_hud.gui"))
anchor_hud = "\t\t\t\tusing = map_list_panels\n"
assert hud.count(anchor_hud) == 1, "ingame_hud.gui changed: update the spawn panel injection"
write("gui/ingame_hud.gui", hud.replace(anchor_hud, anchor_hud + "\t\t\t\tdw_spawn_panel = {}\n"))

# the button under the Ledger: vanilla's sidebar file with one button added after the Ledger's
bar = read(os.path.join(GAME, "gui", "information_panel_bar.gui"))
anchor_pos = "@maplist_position = 580"
anchor_btn = '\t\t\t\t\ttooltip = "MAP_LIST_TOOLTIP"\n\t\t\t\t\tinput_action = map_list\n\t\t\t\t}\n'
assert bar.count(anchor_pos) == 1 and bar.count(anchor_btn) == 1, \
    "information_panel_bar.gui changed: update the spawn panel button injection"
bar = bar.replace(anchor_pos, anchor_pos + "\n@dw_spawn_panel_position = 620")
bar = bar.replace(anchor_btn, anchor_btn + """
				### DECENTRALISED WORLD: SPAWN PANEL
				sidebar_label_button_small = {
					position = { -100 @dw_spawn_panel_position }
					blockoverride "onclick" {
						onclick = "[GetVariableSystem.Toggle( 'dw_spawn_panel' )]"
						onclick = "[InformationPanelBar.ClosePanel]"
						onclick = "[MapListPanelManager.CloseCurrentPanel]"
					}
				}

				sidebar_label_text_small = {
					position = { -100 @dw_spawn_panel_position }
					text = "DW_SPAWN_PANEL_LABEL"
				}

				widget = {
					position = { 0 @dw_spawn_panel_position }
					using = clickthrough_blocker
					using = sidebar_button_size_small
					using = selected_sidepanel_animation_small
					blockoverride "selected_visibility" {
						visible = "[GetVariableSystem.Exists( 'dw_spawn_panel' )]"
					}
					sidepanel_button_small = {
						blockoverride "icon" {
							texture = "gfx/interface/main_hud/outliner_btn.dds"
						}
						blockoverride "button_selected" {
							visible = "[GetVariableSystem.Exists( 'dw_spawn_panel' )]"
						}
						onclick = "[GetVariableSystem.Toggle( 'dw_spawn_panel' )]"
						onclick = "[InformationPanelBar.ClosePanel]"
						onclick = "[MapListPanelManager.CloseCurrentPanel]"
					}
				}

				sidebar_tooltip_area_small = {
					position = { 0 @dw_spawn_panel_position }
					tooltip = "DW_SPAWN_PANEL_TOOLTIP"
				}
""")
write("gui/information_panel_bar.gui", bar)

panel_loc = ["l_english:",
             ' DW_SPAWN_PANEL_LABEL: "Nations"',
             ' DW_SPAWN_PANEL_TOOLTIP: "Open the panel to place nations on the map"',
             ' DW_SPAWN_PANEL_TITLE: "Place Nations"',
             ' DW_TAB_RECOGNISED: "Recognized"',
             ' DW_TAB_RECOGNISED_TT: "Recognised centralised nations, with their own borders"',
             ' DW_TAB_UNRECOGNISED: "Unrecognized"',
             ' DW_TAB_UNRECOGNISED_TT: "Unrecognised centralised nations, with their own borders"',
             ' DW_TAB_SINGLES: "Single Province"',
             ' DW_NO_COUNTRY: "Play as or observe a country to place nations."',
             ' DW_TAB_SINGLES_TT: "Nations placed on a single province, to colonise the world"',
             ' DW_EMPTY_LIST: "Nothing to place yet."',
             ' DW_SORT_BY: "Sort by"', ' DW_COL_NAME: "Name"', ' DW_COL_TAG: "Tag"',
             ' DW_COL_CULTURE: "Culture"', ' DW_COL_RELIGION: "Religion"',
             ' DW_STATES_TT: "States it is given land in, whole or in part"',
             ' DW_STATUS_ON_MAP: "#g Placed#!"'] + panel_loc
write("localization/english/dw_panel_l_english.yml", "\n".join(panel_loc) + "\n")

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
  "short_description": "The whole world is decentralised: as an observer, place recognised and unrecognised nations, with their own borders or on a single province with Frontier Colonisation, among culture-based decentralised peoples.",
  "tags": [],
  "relationships": [],
  "game_custom_data": {
    "multiplayer_synchronized": true
  }
}
""" % (MOD_NAME, SUPPORTED_VERSION), bom=False)

# ---------------------------------------------------------------- report
rep = ["Decentralised World - generation report", ""]
rep.append("Decentralised tags (one per majority culture): %d (%s .. %s), covering %d states"
           % (len(ds_tags), ds_tags[0], ds_tags[-1], len(ds_states)))
rep.append("Placed from the spawn panel: %d potential nations, %d singles"
           % (len(POTENTIAL_NATIONS), len(SINGLES)))
rep.append("")
rep.append("Spawn panel rows (id, tab, tag, kind, capital, capital province, states, provinces, ~pops, claims):")
for vid, e in panel_rows.items():
    rep.append("  %-14s %-6s %s  %-12s %-24s %s  %3d states %4d provinces  %s  %d claims" % (
        vid, e["tab"], e["tag"], e["kind"], e["cap"], e["cap_p"], len(e["by_state"]), len(e["provs"]),
        fmt_pop(e["pop"]), len(e["claims"])))
if panel_no_flag:
    rep.append("  No flag drawn (a colour swatch instead; give a \"flag\" or run _tools/render_flags.py): "
               + ", ".join(panel_no_flag))
rep.append("")
rep.append("Stripped from vanilla global history: " +
           ", ".join("%s x%d" % kv for kv in sorted(hist_dropped.items())))
rep.append("")
rep.append("Decentralised tags (tag, name, culture, flag/map colour, capital, states):")
for t in ds_tags:
    e = ds_info[t]
    rep.append("  %s  %-24s %-20s %-12s %s  [%s]" % (t, e["name"], e["culture"], e["rgb"], e["capital"],
                                                     " ".join(x.replace("STATE_", "") for x in e["states"])))
write("dw_generation_report.txt", "\n".join(rep) + "\n", bom=False)
print("\n".join(rep[:5]))
