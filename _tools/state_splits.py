"""States divided between several Class 3 culture tags instead of going whole to the majority culture.

Hand-edited data, read by generate_decentralised_world.py.

sections: culture -> anchor points (x, y) in provinces.png pixels (see province_centroids.csv).
    Every province of the state goes to the culture of its nearest anchor; add more anchors
    to shape a section. The culture's Class 3 tag gets that land (a tag is created if the
    culture isn't the majority anywhere). A Class 1/2 capital province in the state stays theirs.
pops: vanilla pop culture -> section culture(s) its pops move to, split by province count.
    A culture with its own section goes there. Any other culture is spread over all sections
    by province count.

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
}
