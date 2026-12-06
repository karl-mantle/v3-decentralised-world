"""States divided between several Class 3 culture tags instead of going whole to the majority culture.

Hand-edited data, read by generate_decentralised_world.py.

sections: culture -> anchor points (x, y) in provinces.png pixels (see province_centroids.csv),
    or a dict with any of:
        anchors     the same anchor points
        provinces   fixed provinces ("x1A2B3C")
        releasable  a tag in country_creation that lists provinces: its provinces in this state
        hub_ring    True: the state's hubs (city, port, farm, mine, wood) and their neighbours
    Fixed provinces (provinces, releasable, hub_ring) are taken first, in section order. Every
    other province goes to the culture of its nearest anchor; add anchors to shape a section.
    The culture's Class 3 tag gets that land (a tag is created if the culture isn't the
    majority anywhere). A Class 1/2 capital province in the state stays theirs.
pops: vanilla pop culture -> section culture(s) its pops move to, split by province count.
    A culture not listed goes to its own section if it has one, else to the "*" entry if
    given, else to the vanilla majority culture's section, else spread over all sections.
convert: vanilla pop culture -> culture it becomes in this state (before pops are placed).

To check a split, regenerate and then render it (writes _previews/<STATE>.png):
    _tools/.venv/Scripts/python.exe _tools/preview_splits.py "<game folder>"
"""

STATE_SPLITS = {
    "STATE_ONTARIO": {
        "sections": {
            # settled Upper Canada: Lake Ontario, Ottawa valley, Georgian Bay, north of Lake Huron
            "anglo_canadian": [(2330, 1005), (2385, 985), (2290, 990), (2250, 1015), (2225, 930), (2190, 945),
                               # Lake Erie shore and Niagara around the Grand River
                               (2252, 1050), (2244, 1063), (2222, 1072), (2282, 1033), (2293, 1027)],
            # Six Nations of the Grand River: Brantford and Caledonia down to the river mouth at Dunnville
            "iroquoian": [(2271, 1045), (2264, 1057), (2285, 1058)],
            # Ojibwe country: Minnesota border, Thunder Bay and the Lake Superior north shore
            "algonquian": [(1950, 875), (1990, 890), (2030, 890), (2100, 880), (2150, 900)],
            # the north: Hudson and James Bay lowlands
            "cree": [(2000, 760), (2100, 730), (2200, 810), (2060, 670)],
        },
        "pops": {
            "franco_canadian": ["anglo_canadian"],
            "metis": ["cree", "algonquian"],     # scattered pockets in the north and west
            "siouan": ["algonquian"],            # by the Minnesota border
        },
    },
    "STATE_QUEBEC": {
        "sections": {
            # St Lawrence valley, Eastern Townships and Gaspe (Anglo-Canadian pops go here too)
            "franco_canadian": [(2280, 950), (2350, 960), (2420, 975), (2470, 950), (2530, 930),
                                (2600, 900), (2640, 880)],
            # James Bay, the interior and the north shore of the Gulf (Cree and Innu country)
            "cree": [(2300, 750), (2350, 850), (2450, 800), (2550, 750), (2650, 820), (2750, 820),
                     (2420, 680)],
            # Nunavik
            "inuit": [(2330, 480), (2420, 560), (2550, 610), (2650, 560)],
        },
    },
    "STATE_NEWFOUNDLAND": {
        "sections": {
            "inuit": [(2700, 700), (2760, 770), (2800, 775)],  # Labrador
            "anglo_canadian": [(2790, 825), (2830, 890)],      # the island
        },
        "pops": {
            "irish": ["anglo_canadian"],
        },
    },
    "STATE_NEW_BRUNSWICK": {    # New Brunswick, Nova Scotia, Prince Edward Island, Cape Breton
        "sections": {
            # Madawaska, Restigouche and the Acadian peninsula
            "franco_canadian": [(2545, 925), (2575, 920), (2605, 925), (2620, 940)],
            "anglo_canadian": [(2560, 975), (2600, 975), (2640, 985), (2680, 960), (2700, 950),
                               (2620, 1010), (2660, 1000)],
        },
    },
    "STATE_MAINE": {
        "sections": {
            # the Upper St John valley (Madawaska), disputed until the 1842 Webster-Ashburton Treaty
            "franco_canadian": [(2520, 915), (2540, 935)],
            "yankee": [(2500, 960), (2540, 970), (2510, 1010)],
        },
        "convert": {
            # vanilla Maine has no Franco-Canadian pops; its Anglo-Canadians (the disputed
            # territory's settlers) become the Madawaska Franco-Canadians
            "anglo_canadian": "franco_canadian",
        },
    },
    "STATE_NEW_YORK": {
        "sections": {
            "iroquoian": {"releasable": "IRO"},  # the Haudenosaunee releasable: upstate New York
            "yankee": [(2420, 1110)],
        },
    },
    # The prairies and British Columbia: Anglo-Canadians around the hubs (trading posts),
    # native peoples on the rural land, Metis spread across the native sections.
    "STATE_ALBERTA": {
        "sections": {
            "anglo_canadian": {"hub_ring": True},
            "siouan": [(1440, 800), (1520, 820), (1500, 750), (1560, 760)],     # Blackfoot plains
            "cree": [(1450, 600), (1550, 600), (1420, 690), (1530, 680)],       # the north
        },
        "pops": {
            "metis": ["siouan", "cree"],
        },
    },
    "STATE_SASKATCHEWAN": {
        "sections": {
            "anglo_canadian": {"hub_ring": True},
            "cree": [(1620, 600), (1720, 600), (1620, 700), (1720, 700), (1650, 770), (1730, 770)],
            "siouan": [(1620, 850), (1690, 860), (1750, 840)],                  # Assiniboine south
        },
        "pops": {
            "metis": ["cree", "siouan"],
        },
    },
    "STATE_MANITOBA": {
        "sections": {
            "anglo_canadian": {"hub_ring": True},                               # Red River and the posts
            "athabaskan": [(1830, 570), (1900, 570), (1850, 600)],              # Dene of the far north
            "cree": [(1820, 680), (1900, 680), (1980, 640), (1930, 760), (1880, 720)],
            "siouan": [(1810, 820), (1830, 870)],                               # Assiniboine south-west
        },
        "pops": {
            "metis": ["athabaskan", "cree", "siouan"],
        },
    },
    "STATE_BRITISH_COLUMBIA": {
        "sections": {
            "anglo_canadian": {"hub_ring": True},
            "salish": [(1180, 860), (1230, 830), (1280, 850), (1150, 810)],     # coast, Fraser, southern interior
            "athabaskan": [(1100, 600), (1200, 600), (1250, 700), (1150, 700), (1300, 780)],
        },
    },
}
