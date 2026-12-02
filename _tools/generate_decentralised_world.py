#!/usr/bin/env python3
"""
Decentralised World - generator for a Victoria 3 mod.

Reads the vanilla game files and writes the mod files.

Usage:
    python3 generate_decentralised_world.py <path to Victoria 3/game> <path to mod folder>

Rules:
  * Vanilla decentralised tags (d-tags) keep their vanilla land, pops and buildings.
  * Every other starting tag (c-tag: recognised / unrecognised / colonial / company)
    keeps ONE province in its capital state (city hub preferred), starts with
    Frontier Colonisation and gets a flat colonisation bonus.
  * The rest of every state goes to a new decentralised tag DS01, DS02, ... - one per culture:
    a state's DS land goes to the tag of its majority culture, named after that culture.
  * In states that already contain a vanilla d-tag, the c-tag land is
    "colonial" when the owner's primary cultures aren't homeland cultures of the state.
    Colonial land goes back to the largest d-tag in that state. Core land goes to the DS tag.
  * A c-tag keeps C_TAG_POP_SHARE of its own vanilla pops in its capital state.
    Everything else goes to whoever now owns the land.
  * Starting diplomacy, treaties, power blocs, armies, lobbies, historical trade and
    lobbies are wiped. C-tags keep their vanilla tech, laws and characters.
"""
import os, re, sys, glob, colorsys, hashlib, collections

# ----------------------------------------------------------------- settings
DS_PREFIX = "DS"
DS_DIGITS = 2                     # DS01 ... DS99, DS100 ...
C_TAG_POP_SHARE = 0.20            # share of a c-tag's own capital-state pops it keeps
DS_TECH_EFFECT = "effect_starting_technology_tier_6_tech"   # same as Air / Noongar
DS_POLITICS_EFFECT = "effect_starting_politics_traditional"
DS_CONSCRIPTION_EFFECT = "effect_native_conscription_5"
DS_TIER = "principality"
# DS tag names are the plural of the culture name ('Norwegians'); fix odd plurals here
DS_NAME_OVERRIDES = {
    "swedish": "Swedes", "danish": "Danes", "finnish": "Finns", "icelandic": "Icelanders",
    "scottish": "Scots", "czech": "Czechs", "polish": "Poles", "turkish": "Turks", "kurdish": "Kurds",
    "wallonian": "Walloons", "serb": "Serbs", "croat": "Croats", "inuit": "Inuit",
    "han": "Han", "yue": "Yue", "min": "Min", "lao": "Lao", "fur": "Fur", "edo": "Edo", "fon": "Fon",
    "tonga": "Tonga", "tigray": "Tigrayans", "ruanda": "Rwandans", "sinhala": "Sinhalese",
    "oriya": "Odias", "kannada": "Kannadigas", "malayalam": "Malayalis", "javan": "Javanese",
    "mayan": "Maya", "quechua": "Quechua", "aimara": "Aymara", "nez_perce": "Nez Perce",
    "hokan": "Hokan Peoples", "dixie": "Southerners",
}
COLONY_CREATION_FACTOR = 0.2      # flat bonus (state_colony_growth_creation_factor)
COLONY_SPEED_MULT = 1.0           # +100% colony growth speed
# Define overrides (NPops). Vanilla slows a colony by 1/(1 + 0.25 per 100k people in the
# colonising + colonised states), which stalls colonies in populous Europe/Asia, and a
# one-province c-tag only ever gets the minimum base growth.
COLONY_MIN_BASE_GROWTH = 0.01     # vanilla MIN_BASE_COLONIAL_GROWTH = 0.005
COLONY_POP_MALUS = 0.05           # vanilla COLONY_SPEED_MALUS_PER_POPULATION_INCREMENT = 0.25
COLONY_MAX_GROWTH = 0.04          # vanilla MAX_COLONIAL_GROWTH = 0.02 (per colony per day)
COLONIAL_AFFAIRS_COST_MULT = -1.0 # c-tags pay no bureaucracy for the Colonial Affairs institution
C_TAG_GOV_ADMIN_LEVEL = 1
NEW_TAG_POP_SHARE = 0.20          # share of its own cultures' pops in its capital state a new (releasable) tag takes
NEW_TAG_FALLBACK_POP_SHARE = 0.05 # share of all pops it takes if none of its cultures live there
# statements stripped from vanilla history to remove the 1836 historical situation
HISTORY_COUNTRY_DROP = ("add_journal_entry", "trigger_event")
HISTORY_GLOBAL_DROP = ("add_journal_entry", "add_contextless_journal_entry", "trigger_event",
                       "add_radicals", "add_radicals_in_state", "add_treasury", "add_modifier",
                       "add_involvement", "create_bidirectional_truce")
# starting tags swapped for another tag everywhere in vanilla history (land, pops, laws, characters...)
TAG_REPLACEMENTS = {"GBR": "ENG"}
# formables that still spawn as one-province nations like releasables
FORMABLES_AS_RELEASABLES = {"IRE", "ZIM", "BGL"}
# new tags that start with DS-style tech and politics instead of copying a vanilla c-tag
NEW_TAGS_DS_STYLE = {"ZIM"}
MOD_NAME = "Decentralised World"
SUPPORTED_VERSION = "1.15.*"
# -------------------------------------------------------------------------

GAME, MOD = sys.argv[1], sys.argv[2]
C = os.path.join(GAME, "common")
H = os.path.join(C, "history")
BOM = "﻿"

# common/ and localization/ are fully generated: clear them so removed outputs don't linger
import shutil
for _d in ("common", "localization"):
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
            # skip to next line / token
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


# ---------------------------------------------------------------- country definitions
defs = {}
for f in sorted(glob.glob(os.path.join(C, "country_definitions", "*.txt"))):
    for k, b in blocks(strip_comments(read(f))):
        st = dict(statements(b))
        cu = re.search(r"cultures\s*=\s*\{([^}]*)\}", b)
        defs[k] = dict(type=st.get("country_type"), capital=st.get("capital"),
                       cultures=cu.group(1).split() if cu else [])


def is_d(tag):
    return defs.get(tag, {}).get("type") == "decentralized"


# ---------------------------------------------------------------- state regions
regions = {}
for f in glob.glob(os.path.join(GAME, "map_data", "state_regions", "*.txt")):
    for k, b in blocks(strip_comments(read(f))):
        st = dict(statements(b))
        pv = re.search(r"provinces\s*=\s*\{([^}]*)\}", b)
        regions[k] = dict(
            id=int(st.get("id", 0)),
            provinces=[p.strip('"').upper().replace("X", "x", 1) for p in pv.group(1).split()] if pv else [],
            hubs=[st[h].strip('"').upper().replace("X", "x", 1) for h in ("city", "port", "farm", "mine", "wood") if h in st],
        )


def norm(p):
    p = p.strip('"')
    return "x" + p[1:].upper()


# ---------------------------------------------------------------- state ownership
states_src = strip_comments(read(os.path.join(H, "states", "00_states.txt")))
states = collections.OrderedDict()
for k, b in blocks(blocks(states_src)[0][1]):
    s = k.replace("s:", "").strip('"')
    owners, extra = [], []
    for kk, bb in blocks(b):
        if kk == "create_state":
            st = dict(statements(bb))
            tag = st["country"].replace("c:", "")
            pv = re.search(r"owned_provinces\s*=\s*\{([^}]*)\}", bb).group(1).split()
            owners.append(dict(tag=tag, provs=[norm(p) for p in pv], state_type=st.get("state_type")))
        else:
            extra.append("\t\t%s = {%s}" % (kk, bb))
    for kk, vv in statements(b):
        extra.append("\t\t%s = %s" % (kk, vv))
    states[s] = dict(owners=owners, extra=extra,
                     homeland=re.findall(r"add_homeland\s*=\s*cu:(\w+)", b))

owned = collections.defaultdict(dict)          # tag -> state -> provs
for s, v in states.items():
    for o in v["owners"]:
        owned[o["tag"]].setdefault(s, []).extend(o["provs"])

ctags = sorted(t for t in owned if not is_d(t))

# capital state + province for each c-tag
cap_state, cap_prov = {}, {}
for t in ctags:
    dc = defs.get(t, {}).get("capital")
    s = dc if dc in owned[t] else max(owned[t], key=lambda x: len(owned[t][x]))
    cap_state[t] = s
    mine = owned[t][s]
    hubs = regions.get(s, {}).get("hubs", [])
    cap_prov[t] = next((h for h in hubs if h in mine), mine[0])

# ---------------------------------------------------------------- reallocate land
def is_core(tag, s):
    return bool(set(defs.get(tag, {}).get("cultures", [])) & set(states[s]["homeland"]))


new_owners = {}      # state -> OrderedDict(tag -> dict(provs, state_type))
dest_of = {}         # (state, ctag) -> destination tag ("@DS" placeholder or d-tag)
for s, v in states.items():
    no = collections.OrderedDict()
    dprov = collections.Counter()
    for o in v["owners"]:
        if is_d(o["tag"]):
            dprov[o["tag"]] += len(o["provs"])
    absorber = dprov.most_common(1)[0][0] if dprov else None

    def add(tag, provs, stype=None):
        e = no.setdefault(tag, dict(provs=[], state_type=stype))
        e["provs"].extend(p for p in provs if p not in e["provs"])

    for o in v["owners"]:
        t = o["tag"]
        if is_d(t):
            add(t, o["provs"], o["state_type"])
            continue
        rest = list(o["provs"])
        if cap_state.get(t) == s and cap_prov[t] in rest:
            add(t, [cap_prov[t]])
            rest.remove(cap_prov[t])
        dest = absorber if (absorber and not is_core(t, s)) else "@DS"
        dest_of[(s, t)] = dest
        if rest:
            add(dest, rest)
    new_owners[s] = no

# DS tags are per culture: each state's DS land goes to the DS tag of the state's majority
# culture (largest culture among its vanilla non-d-tag pops), one tag per culture worldwide.
state_culture_pops = collections.defaultdict(collections.Counter)   # state -> culture -> pops
for f in glob.glob(os.path.join(H, "pops", "*.txt")):
    top = blocks(strip_comments(read(f)))
    for k, b in blocks(top[0][1]) if top else []:
        s = k.replace("s:", "")
        for rk, rb in blocks(b):
            if is_d(rk.replace("region_state:", "")):
                continue
            for pk, pb in blocks(rb):
                cu = re.search(r"culture\s*=\s*(\w+)", pb)
                sz = re.search(r"size\s*=\s*(\d+)", pb)
                if pk == "create_pop" and cu and sz:
                    state_culture_pops[s][cu.group(1)] += int(sz.group(1))

ds_states = sorted((s for s in new_owners if new_owners[s].get("@DS", {}).get("provs")),
                   key=lambda s: regions.get(s, {}).get("id", 99999))
ds_culture = {}
for s in ds_states:
    c = state_culture_pops[s].most_common(1)
    ds_culture[s] = c[0][0] if c else (states[s]["homeland"] or ["british"])[0]
ds_cultures = list(dict.fromkeys(ds_culture[s] for s in ds_states))   # numbered by first state id
ds_of_culture = {c: "%s%0*d" % (DS_PREFIX, DS_DIGITS, i + 1) for i, c in enumerate(ds_cultures)}
ds_tag = {s: ds_of_culture[ds_culture[s]] for s in ds_states}
ds_tags = [ds_of_culture[c] for c in ds_cultures]
ds_info = {ds_of_culture[c]: dict(culture=c, states=[s for s in ds_states if ds_culture[s] == c])
           for c in ds_cultures}
for t, e in ds_info.items():   # capital: the state with most of the culture's pops
    e["capital"] = max(e["states"], key=lambda s: state_culture_pops[s][e["culture"]])
ds_set = set(ds_tags)
for s, no in new_owners.items():
    if "@DS" in no:
        e = no.pop("@DS")
        if s in ds_tag:
            no[ds_tag[s]] = e


def resolve(s, t):
    d = dest_of.get((s, t), "@DS")
    if d == "@DS":
        d = ds_tag.get(s)
    return d


# ---------------------------------------------------------------- new one-province nations
# Tags that don't exist at start (releasables) become one-province c-tags in their defined
# capital state. Formables (country_formation) and decentralised/dynamic tags are skipped.
formables = set()
for f in glob.glob(os.path.join(C, "country_formation", "*.txt")):
    formables.update(k for k, _ in blocks(strip_comments(read(f))))
vprov = {p: o["tag"] for v in states.values() for o in v["owners"] for p in o["provs"]}

# safe lines from vanilla country history, to copy onto new tags
hist = {}
for f in glob.glob(os.path.join(H, "countries", "*.txt")):
    top = blocks(strip_comments(read(f)).replace("?=", "="))
    for k, b in blocks(top[0][1]) if top else []:
        hist[k.replace("c:", "")] = ["%s = %s" % (kk, vv) for kk, vv in statements(b)
                                     if kk in ("activate_law", "add_technology_researched", "set_tax_level")
                                     or (kk.startswith("effect_starting_") and vv == "yes")]

pop_hist = {}
for f in glob.glob(os.path.join(H, "population", "*.txt")):
    top = blocks(strip_comments(read(f)).replace("?=", "="))
    for k, b in blocks(top[0][1]) if top else []:
        pop_hist[k.replace("c:", "")] = ["%s = %s" % (kk, vv) for kk, vv in statements(b)
                                         if kk.startswith("effect_starting_pop_") and vv == "yes"]

newtags, new_parent, new_skipped = [], {}, []
taken = set(cap_prov.values())
for t in sorted(defs):
    d = defs[t]
    s = d["capital"]
    if (t in owned or t in TAG_REPLACEMENTS or (t in formables and t not in FORMABLES_AS_RELEASABLES)
            or d["type"] in (None, "decentralized") or s not in new_owners):
        continue
    no = new_owners[s]
    owner_of = {p: o for o, e in no.items() for p in e["provs"]}
    pick = None
    for p in list(dict.fromkeys(regions.get(s, {}).get("hubs", []) + regions.get(s, {}).get("provinces", []))):
        o = owner_of.get(p)
        if o and p not in taken and (o in ds_set or is_d(o)) and len(no[o]["provs"]) > 1:
            pick = p
            break
    if not pick:
        new_skipped.append((t, s))
        continue
    o = owner_of[pick]
    no[o]["provs"].remove(pick)
    no[t] = dict(provs=[pick], state_type=None)
    taken.add(pick)
    cap_state[t], cap_prov[t] = s, pick
    vo = vprov.get(pick)
    if not vo or is_d(vo):   # copy from the biggest vanilla c-tag in the state, if any
        cs = collections.Counter({x["tag"]: len(x["provs"]) for x in states[s]["owners"] if not is_d(x["tag"])})
        vo = cs.most_common(1)[0][0] if cs else None
    new_parent[t] = (o, None if t in NEW_TAGS_DS_STYLE else vo)
    newtags.append(t)


# ---------------------------------------------------------------- claims
# Vanilla claims are dropped. Each c-tag claims the states of its "historical extent" whose
# majority culture is one of its primary cultures: for a starting tag, the states it owned in
# vanilla; for a new (releasable) tag, every state where its culture is the majority.
# Every c-tag also claims its own capital state.
majority = {s: c.most_common(1)[0][0] for s, c in state_culture_pops.items() if c}
claims = collections.defaultdict(set)      # state -> tags
for t in ctags + newtags:
    cults = set(defs.get(t, {}).get("cultures", []))
    extent = owned[t].keys() if t in owned else majority.keys()
    for s in extent:
        if s in states and majority.get(s) in cults:
            claims[s].add(t)
    claims[cap_state[t]].add(t)

# ---------------------------------------------------------------- states file
out = ["STATES = {"]
for s, v in states.items():
    v["extra"] = [l for l in v["extra"] if not l.strip().startswith("add_claim")]
    v["extra"] += ["\t\tadd_claim = c:%s" % t for t in sorted(claims.get(s, ()))]
    out.append("\ts:%s = {" % s)
    for t, e in new_owners[s].items():
        out.append("\t\tcreate_state = {")
        out.append("\t\t\tcountry = c:%s" % t)
        out.append("\t\t\towned_provinces = { %s }" % " ".join(e["provs"]))
        if e.get("state_type"):
            out.append("\t\t\tstate_type = %s" % e["state_type"])
        out.append("\t\t}")
    out.append("")
    out.extend(v["extra"])
    out.append("\t}")
out.append("}")
write("common/history/states/00_states.txt", "\n".join(out) + "\n")

# ---------------------------------------------------------------- pops


def scale_pop(body, f):
    m = re.search(r"size\s*=\s*(\d+)", body)
    n = int(round(int(m.group(1)) * f))
    return (re.sub(r"size\s*=\s*\d+", "size = %d" % n, body), n) if n > 0 else (None, 0)


for f in sorted(glob.glob(os.path.join(H, "pops", "*.txt"))):
    src = strip_comments(read(f))
    top = blocks(src)
    if not top:
        continue
    out = ["POPS = {"]
    for k, b in blocks(top[0][1]):
        s = k.replace("s:", "")
        if s not in states:
            continue
        bucket = collections.OrderedDict((t, []) for t in new_owners[s])
        for rk, rb in blocks(b):
            t = rk.replace("region_state:", "")
            pops = [pb for pk, pb in blocks(rb) if pk == "create_pop"]
            if is_d(t) and t in bucket:
                bucket[t].extend(pops)
                continue
            dest = resolve(s, t)
            for pb in pops:
                if cap_state.get(t) == s and t in bucket:
                    keep, _ = scale_pop(pb, C_TAG_POP_SHARE)
                    give, _ = scale_pop(pb, 1 - C_TAG_POP_SHARE)
                    if keep: bucket[t].append(keep)
                    target = dest if dest in bucket else t
                    if give: bucket[target].append(give)
                else:
                    target = dest if dest in bucket else next(iter(bucket), None)
                    if target:
                        bucket[target].append(pb)
        # new tags take NEW_TAG_POP_SHARE of their own cultures' pops from the other non-c-tags here
        for t in newtags:
            if cap_state[t] != s:
                continue
            cults = set(defs[t]["cultures"])
            donors = [d for d in bucket if d in ds_set or is_d(d)]
            mine = [(d, i) for d in donors for i, pb in enumerate(bucket[d])
                    if re.search(r"culture\s*=\s*(\w+)", pb).group(1) in cults]
            share = NEW_TAG_POP_SHARE
            if not mine:     # none of its cultures live here: take a small slice of everyone
                mine = [(d, i) for d in donors for i in range(len(bucket[d]))]
                share = NEW_TAG_FALLBACK_POP_SHARE
            for d, i in mine:
                pb = bucket[d][i]
                give, _ = scale_pop(pb, share)
                keep, _ = scale_pop(pb, 1 - share)
                if give:
                    bucket[t].append(give)
                    bucket[d][i] = keep
            for d in donors:
                bucket[d] = [pb for pb in bucket[d] if pb]
        out.append("\ts:%s = {" % s)
        for t, pops in bucket.items():
            if not pops:
                continue
            out.append("\t\tregion_state:%s = {" % t)
            for pb in pops:
                lines = [l.strip() for l in pb.strip().splitlines() if l.strip()]
                out.append("\t\t\tcreate_pop = {")
                out.extend("\t\t\t\t" + l for l in lines)
                out.append("\t\t\t}")
            out.append("\t\t}")
        out.append("\t}")
    out.append("}")
    write("common/history/pops/" + os.path.basename(f), "\n".join(out) + "\n")

write("common/history/pops/100_pops_example.txt", "POPS = {\n}\n")

# ---------------------------------------------------------------- buildings
had_port = set()
had_gov = set()      # tags with a vanilla government administration (i.e. they have Bureaucracy)
for f in sorted(glob.glob(os.path.join(H, "buildings", "*.txt"))):
    src = strip_comments(read(f))
    top = blocks(src)
    out = ["BUILDINGS = {"]
    for k, b in blocks(top[0][1]) if top else []:
        s = k.replace("s:", "")
        if s not in states:
            continue
        out.append("\ts:%s = {" % s)
        for rk, rb in blocks(b):
            t = rk.replace("region_state:", "")
            if re.search(r'building\s*=\s*"?building_government_administration"?', rb):
                had_gov.add(t)
            if t not in new_owners[s]:
                continue
            if is_d(t):
                # keep d-tag buildings unless they reference another country
                kept = [cb for ck, cb in blocks(rb) if ck == "create_building"
                        and not [x for x in re.findall(r"c:(\w+)", cb) if x != t]]
                if kept:
                    out.append("\t\tregion_state:%s = {" % t)
                    out.extend("\t\t\tcreate_building = {%s}" % cb for cb in kept)
                    out.append("\t\t}")
            elif cap_state.get(t) == s and re.search(r'building\s*=\s*"?building_port"?', rb):
                had_port.add(t)
        out.append("\t}")
    out.append("}")
    write("common/history/buildings/" + os.path.basename(f), "\n".join(out) + "\n")

# basic buildings for every c-tag in its capital province
out = ["BUILDINGS = {"]
for t in ctags + newtags:
    # admin building only where the tag (or a new tag's copy source) had one in vanilla:
    # it needs Bureaucracy, which many unrecognised nations don't start with
    gov_src = new_parent[t][1] if t in new_parent else t
    if gov_src not in had_gov and t not in had_port:
        continue
    out.append("\ts:%s = {\n\t\tregion_state:%s = {" % (cap_state[t], t))
    if gov_src in had_gov:
        out.append('\t\t\tcreate_building = {\n\t\t\t\tbuilding = "building_government_administration"\n'
                   '\t\t\t\tadd_ownership = { country = { country = "c:%s" levels = %d } }\n'
                   '\t\t\t\treserves = 1\n\t\t\t}' % (t, C_TAG_GOV_ADMIN_LEVEL))
    if t in had_port:
        out.append('\t\t\tcreate_building = {\n\t\t\t\tbuilding = "building_port"\n'
                   '\t\t\t\tadd_ownership = { country = { country = "c:%s" levels = 1 } }\n'
                   '\t\t\t\treserves = 1\n\t\t\t\tactivate_production_methods = { "pm_anchorage" }\n\t\t\t}' % t)
    out.append("\t\t}\n\t}")
out.append("}")
write("common/history/buildings/zz_dw_ctag_buildings.txt", "\n".join(out) + "\n")

# ---------------------------------------------------------------- country definitions for DS tags
def color_for(tag):
    h = int(hashlib.md5(tag.encode()).hexdigest()[:8], 16)
    r, g, b = colorsys.hsv_to_rgb((h % 360) / 360.0, 0.35 + (h >> 9) % 35 / 100.0, 0.55 + (h >> 17) % 35 / 100.0)
    return "%d %d %d" % (r * 255, g * 255, b * 255)


culture_rgb = {}
for f in glob.glob(os.path.join(C, "cultures", "*.txt")):
    for k, b in blocks(strip_comments(read(f))):
        m = re.search(r"color\s*=\s*rgb\s*\{\s*(\d+)\s+(\d+)\s+(\d+)\s*\}", b)
        if m:
            culture_rgb[k] = "%s %s %s" % m.groups()

out = []
for t in ds_tags:
    e = ds_info[t]
    out.append("%s = {\n\tcolor = { %s }\n\tcountry_type = decentralized\n\ttier = %s\n\tcultures = { %s }\n\tcapital = %s\n}\n"
               % (t, culture_rgb.get(e["culture"]) or color_for(t), DS_TIER, e["culture"], e["capital"]))
write("common/country_definitions/zz_dw_ds_countries.txt", "\n".join(out))

# ---------------------------------------------------------------- country history
out = ["COUNTRIES = {"]
for t in newtags:   # tech, laws and tax from the vanilla owner; DS-style if there is none
    vo = new_parent[t][1]
    lines = hist.get(vo) if vo else [DS_TECH_EFFECT + " = yes", DS_POLITICS_EFFECT + " = yes"]
    out.append("\tc:%s ?= {\n%s\n\t}" % (t, "\n".join("\t\t" + l for l in lines or [])))
for t in ctags + newtags:
    out.append("\tc:%s ?= {\n\t\tadd_technology_researched = colonization\n"
               "\t\tactivate_law = law_type:law_frontier_colonization\n"
               "\t\tadd_modifier = { name = dw_frontier_charter }\n\t}" % t)
for t in ds_tags:
    out.append("\tc:%s ?= {\n\t\t%s = yes\n\t\t%s = yes\n\t\t%s = yes\n\t}"
               % (t, DS_TECH_EFFECT, DS_POLITICS_EFFECT, DS_CONSCRIPTION_EFFECT))
out.append("}")
write("common/history/countries/zz_dw_setup.txt", "\n".join(out) + "\n")

out = ["POPULATION = {"]
for t in ds_tags:
    out.append("\tc:%s ?= {\n\t\teffect_starting_pop_wealth_low = yes\n\t\teffect_starting_pop_literacy_baseline = yes\n\t}" % t)
for t in newtags:
    vo = new_parent[t][1]
    lines = pop_hist.get(vo) if vo else None
    lines = lines or ["effect_starting_pop_wealth_low = yes", "effect_starting_pop_literacy_baseline = yes"]
    out.append("\tc:%s ?= {\n%s\n\t}" % (t, "\n".join("\t\t" + l for l in lines)))
out.append("}")
write("common/history/population/zz_dw_ds_population.txt", "\n".join(out) + "\n")

write("common/static_modifiers/zz_dw_static_modifiers.txt",
      "dw_frontier_charter = {\n\ticon = gfx/interface/icons/timed_modifier_icons/modifier_flag_positive.dds\n"
      "\tstate_colony_growth_creation_factor = %s\n\tstate_colony_growth_speed_mult = %s\n"
      "\tcountry_institution_cost_institution_colonial_affairs_mult = %s\n}\n"
      % (COLONY_CREATION_FACTOR, COLONY_SPEED_MULT, COLONIAL_AFFAIRS_COST_MULT))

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


# 1836 situation: starting journal entries and scripted events in country history, and the
# historical conditions (radicals, debts, modifiers, truces, involvement) in global history.
# Identity variables, ideologies, tech and laws stay.
hist_dropped = collections.Counter()
for f in glob.glob(os.path.join(H, "countries", "*.txt")):
    src = strip_comments(read(f))
    new, dropped = drop_statements(src, HISTORY_COUNTRY_DROP)
    if dropped:
        write("common/history/countries/" + os.path.basename(f), new.lstrip(BOM))
        hist_dropped.update(dropped)
for f in glob.glob(os.path.join(H, "global", "*.txt")):
    new, dropped = drop_statements(strip_comments(read(f)), HISTORY_GLOBAL_DROP)
    write("common/history/global/" + os.path.basename(f), new.lstrip(BOM))
    hist_dropped.update(dropped)

write("common/defines/zz_dw_defines.txt",
      "NPops = {\n\tMIN_BASE_COLONIAL_GROWTH = %s\n\tCOLONY_SPEED_MALUS_PER_POPULATION_INCREMENT = %s\n"
      "\tMAX_COLONIAL_GROWTH = %s\n}\n"
      % (COLONY_MIN_BASE_GROWTH, COLONY_POP_MALUS, COLONY_MAX_GROWTH))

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
    n = DS_NAME_OVERRIDES.get(c, plural(adj))
    ds_info[t]["name"] = n
    loc += [' %s: "%s"' % (t, n), ' %s_ADJ: "%s"' % (t, adj), ' %s_FLAVOR_TEXT: "$DECENTRALIZED_FLAVOR_TEXT$"' % t]
loc += [' dw_frontier_charter: "Frontier Charter"',
        ' dw_frontier_charter_desc: "Our people have been granted broad licence to settle the lands beyond our borders."']
write("localization/english/dw_l_english.yml", "\n".join(loc) + "\n")

# vanilla history files that mention a replaced tag and weren't generated above: override them
# with the tag swapped so characters, population, governments etc. carry over (GBR -> ENG)
replaced_files = []
if TAG_RE:
    for f in glob.glob(os.path.join(H, "**", "*.txt"), recursive=True):
        rel = os.path.join("common", "history", os.path.relpath(f, H))
        with open(f, encoding="utf-8-sig") as fh:
            raw = fh.read()
        if os.path.normpath(rel) not in written and TAG_RE.search(raw):
            write(rel, read(f))
            replaced_files.append(rel.replace("\\", "/"))

write(".metadata/metadata.json", """{
  "name": "%s",
  "id": "",
  "version": "1.0.0",
  "supported_game_version": "%s",
  "short_description": "The whole world is decentralised: every centralised nation starts as a single province in its capital, with Frontier Colonisation.",
  "tags": [],
  "relationships": [],
  "game_custom_data": {
    "multiplayer_synchronized": true
  }
}
""" % (MOD_NAME, SUPPORTED_VERSION), bom=False)

# ---------------------------------------------------------------- report
rep = ["Decentralised World - generation report", ""]
rep.append("C-tags (single province): %d" % len(ctags))
rep.append("New DS tags (one per majority culture): %d (%s .. %s), covering %d states"
           % (len(ds_tags), ds_tags[0], ds_tags[-1], len(ds_states)))
rep.append("")
rep.append("C-tag capitals (tag, state, province, own vanilla capital?):")
for t in ctags:
    rep.append("  %s  %-32s %s  %s" % (t, cap_state[t], cap_prov[t],
                                       "" if cap_state[t] == defs.get(t, {}).get("capital") else "<- defined capital %s not owned" % defs.get(t, {}).get("capital")))
rep.append("")
rep.append("New one-province nations: %d (tag, state, province, province taken from, tech/laws copied from)" % len(newtags))
for t in newtags:
    rep.append("  %s  %-32s %s  from %-6s copy %s" % (t, cap_state[t], cap_prov[t], new_parent[t][0],
                                                      new_parent[t][1] or "(DS-style)"))
rep.append("Skipped (no free province in capital state): %d" % len(new_skipped))
for t, s in new_skipped:
    rep.append("  %s  %s" % (t, s))
rep.append("")
on_map = {t for no in new_owners.values() for t in no}
major = set()
for f in glob.glob(os.path.join(C, "country_formation", "*.txt")):
    major.update(k for k, b in blocks(strip_comments(read(f))) if re.search(r"is_major_formation\s*=\s*yes", b))
missing = collections.defaultdict(list)
for t in sorted(defs):
    if t in on_map:
        continue
    d = defs[t]
    why = ("major formable" if t in major else "formable" if t in formables
           else "dynamic" if d["type"] is None else "decentralised" if d["type"] == "decentralized"
           else "no capital state" if d["capital"] not in new_owners else "no free province")
    missing[why].append(t)
rep.append("Defined in vanilla but not on the map: %d" % sum(len(v) for k, v in missing.items() if k != "dynamic"))
for why in ("major formable", "formable", "decentralised", "no capital state", "no free province"):
    if missing[why]:
        rep.append("  %s (%d):" % (why, len(missing[why])))
        for t in missing[why]:
            n = vanilla_loc.get(t, "?")
            rep.append("    %s  %-32s %s" % (t, n, defs[t]["capital"] or "-"))
rep.append("  (plus %d dynamic placeholder tags)" % len(missing["dynamic"]))
rep.append("")
rep.append("Stripped from vanilla country/global history: " +
           ", ".join("%s x%d" % kv for kv in sorted(hist_dropped.items())))
rep.append("")
rep.append("Colonial land returned to existing d-tags:")
for (s, t), d in sorted(dest_of.items()):
    if d != "@DS":
        rep.append("  %s: %s -> %s" % (s, t, d))
rep.append("")
rep.append("DS tags (tag, name, culture, capital, states):")
for t in ds_tags:
    e = ds_info[t]
    rep.append("  %s  %-24s %-20s %s  [%s]" % (t, e["name"], e["culture"], e["capital"],
                                               " ".join(x.replace("STATE_", "") for x in e["states"])))
write("dw_generation_report.txt", "\n".join(rep) + "\n", bom=False)
print("\n".join(rep[:4]))
print("New one-province nations: %d, skipped: %d" % (len(newtags), len(new_skipped)))
