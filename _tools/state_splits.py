"""States divided between several Class 3 culture tags instead of going whole to the majority culture.

Hand-edited data, read by generate_decentralised_world.py.

sections: culture -> anchor points (x, y) in provinces.png pixels (see province_centroids.csv),
    or a dict with any of:
        anchors     the same anchor points
        provinces   fixed provinces ("x1A2B3C")
        releasable  a tag in country_creation that lists provinces: its provinces in this state
        hub_ring    True: the state's hubs (city, port, farm, mine, wood) and their neighbours
        pocket      [(x, y, n)]: the n provinces nearest each point (a small enclave)
    Fixed provinces (provinces, releasable, hub_ring, pocket) are taken first, in section order. Every
    other province goes to the culture of its nearest anchor; add anchors to shape a section.
    The culture's Class 3 tag gets that land (a tag is created if the culture isn't the
    majority anywhere). A Class 1/2 capital province in the state stays theirs.
pops: vanilla pop culture -> section culture(s) its pops move to, split by province count.
    A culture not listed goes to its own section if it has one, else to the "*" entry if
    given, else to the vanilla majority culture's section, else spread over all sections.
    A dict instead of a list gives the shares: {"afro_american": 0.8, "dixie": 0.2}.
convert: vanilla pop culture -> culture it becomes in this state (before pops are placed).

To check a split, regenerate and then render it (writes _previews/<STATE>.png):
    _tools/.venv/Scripts/python.exe _tools/preview_splits.py "<game folder>"
"""

# Cultures that are the majority in no vanilla state get Class 3 tags after the vanilla-majority ones,
# numbered in this order (DS219 onwards). Append-only: a culture that loses all its land keeps its
# place here so the tags after it are not renumbered (ashkenazi's DS234 is now a gap).
SPLIT_CULTURE_ORDER = [
    "iroquoian", "algonquian", "pueblo", "apache", "comanche", "cajun", "muskogean", "zapotec", "miskito",
    "nordestino", "tupinamba", "amazonic", "sami", "karelian", "east_german", "ashkenazi", "szekely",
    "bosniak", "aragonese", "beja", "nuba", "dinka", "assyrian", "scottish_gaelic", "haratin", "mixtec", "guajiro", "sorb", "mari", "udmurt", "mordvin", "bashkir", "ossetian", "ainu", "abkhazian", "kho", "nuer", "luo",
    "swahili", "yao", "nyamwezi", "sukuma", "maasai", "rundi", "chewa", "sena", "nguni", "kikuyu", "afar", "sidama", "boer", "griqua", "kavango_bantu",
    "bassa", "senufo", "dyula", "ewe", "tiv", "ibibio",
    "luba", "fang", "baguirmi", "sara", "naga", "kachin",
    "hakka", "batak", "balinese", "moro", "ilocano", "lushai", "mon", "zhuang", "champa", "miao", "yi", "yuanzhumin", "gondi", "chhattisgarhi", "bageli", "pahari", "manipuri", "deccani",
]

# Class 3 capitals: by default the state with most of the culture's pops. Pin one here when that state
# is only an outlying pocket (the Tver Karelians outnumber East Karelia's).
SPLIT_CAPITALS = {
    "karelian": "STATE_EAST_KARELIA",
    "armenian": "STATE_ERZURUM",          # as before the Tiflis and Javakheti pockets were added
    "ossetian": "STATE_NORTH_CAUCASUS",   # not South Ossetia
    "nilotic": "STATE_RIFT_VALLEY",       # not the Toposa and Bari of Equatoria
    "dyula": "STATE_IVORY_COAST",         # Kong, not the Bobo-Dioulasso land of Volta
    "tiv": "STATE_NIGERIA",               # the Benue valley, not vanilla's Igala and Idoma "Tiv"
    "equatorial_bantu": "STATE_SOUTH_CAMEROON",   # not the Niger Delta's Ijaw
    "herero": "STATE_HEREROLAND",         # not the Kuvale of southern Angola
}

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
            "siouan": {"owners": ["BLF"], "anchors": [(1440, 820), (1500, 850)]},     # the Blackfoot (and Stoney in the Rockies)
            "cree": {"owners": ["IRC"], "anchors": [(1470, 700), (1530, 690), (1430, 680)]},  # the Iron Confederacy and the parkland
            "athabaskan": [(1430, 580), (1500, 570), (1570, 580), (1400, 620)],      # Beaver, Chipewyan and Slavey: the north
        },
        "pops": {
            "metis": ["siouan", "cree"],
        },
        "convert": {
            "cree": {"athabaskan": 0.3},         # vanilla has no Dene here
        },
    },
    "STATE_SASKATCHEWAN": {
        "sections": {
            "cree": {"owners": ["IRC"], "anchors": [(1650, 680), (1720, 680), (1680, 640)]},  # Plains Cree and the forest
            "siouan": [(1620, 850), (1660, 860)],                                      # the south-west (Assiniboine, Gros Ventre)
            "athabaskan": [(1630, 570), (1700, 570), (1760, 580)],                    # the Chipewyan north
        },
        "pops": {
            "metis": ["cree", "siouan"],
        },
        "convert": {
            "cree": {"athabaskan": 0.15},
        },
    },
    "STATE_MANITOBA": {
        "sections": {
            "athabaskan": [(1830, 570), (1900, 570), (1850, 600)],              # Dene of the far north
            "cree": [(1820, 680), (1900, 680), (1980, 640), (1930, 760), (1880, 720)],
            "siouan": [(1810, 820), (1830, 870)],                               # Assiniboine south-west
        },
        "pops": {
            "metis": ["athabaskan", "cree", "siouan"],
        },
        "convert": {
            "cree": {"athabaskan": 0.15},        # the Sayisi Dene of the far north
        },
    },
    "STATE_BRITISH_COLUMBIA": {
        "sections": {
            "anglo_canadian": {"provinces": ["x38DFFE", "xE06C22", "x4D3ACE", "x515BE2"]},   # Vancouver
            "salish": [(1180, 860), (1230, 830), (1280, 850), (1150, 810)],     # coast, Fraser, southern interior
            "athabaskan": [(1100, 600), (1200, 600), (1250, 700), (1150, 700), (1300, 780)],
        },
    },

    # ---------------------------------------------------------------- the American West
    "STATE_WASHINGTON": {
        "sections": {
            # Puget Sound, the coast and the lower Columbia, west of the Cascades
            "salish": [(1309, 931), (1296, 948), (1275, 951), (1304, 897), (1274, 925), (1321, 934),
                       (1303, 985), (1319, 971), (1327, 905)],
            # the Columbia plateau: Yakama, Spokane, Walla Walla, Okanogan
            "nez_perce": [(1353, 934), (1351, 960), (1422, 930), (1401, 975), (1371, 908)],
        },
        "pops": {
            "yankee": ["salish"],                # Fort Vancouver and the Puget Sound settlers
        },
    },
    "STATE_OREGON": {
        "sections": {
            "yankee": {"pocket": [(1303, 995, 3)]},  # Oregon City and the lower Willamette
            "salish": [(1301, 991), (1294, 1008), (1292, 1032), (1271, 1019), (1286, 1055), (1297, 1080),
                       (1275, 971)],
            # east of the Cascades: the Great Basin and the Blue Mountains
            "paiute": [(1386, 1044), (1322, 1083), (1357, 1083), (1433, 1033), (1391, 986), (1334, 1032),
                       (1335, 988)],
        },
        "pops": {
            "nez_perce": ["paiute"],             # the Wallowa country, north-east
        },
    },
    "STATE_IDAHO": {
        "sections": {
            "nez_perce": {"owners": ["NZP"], "anchors": [(1435, 928), (1452, 980)]},   # Nez Perce, Coeur d'Alene
            "paiute": {"owners": ["BNN"], "anchors": [(1451, 1044)]},                 # Shoshone-Bannock, the Snake plain
        },
        "pops": {
            "yankee": ["paiute"],
            "anglo_canadian": ["nez_perce"],
        },
    },
    "STATE_MONTANA": {
        "sections": {
            "salish": {"owners": ["SLS"]},                                              # the Flathead nation
            "dakota": {"owners": ["LKT"], "anchors": [(1696, 995), (1712, 985), (1683, 1007)]},  # Lakota, the Powder River
            "siouan": [(1561, 935), (1626, 984), (1604, 948), (1596, 904), (1666, 915), (1691, 918), (1712, 935)],  # Blackfoot, Crow, Assiniboine
        },
    },
    "STATE_WYOMING": {
        "sections": {
            "salish": {"owners": ["SLS"]},
            "paiute": {"owners": ["BNN"], "anchors": [(1612, 1100), (1582, 1094)]},  # Shoshone and Bannock
            "dakota": {"owners": ["LKT"]},                                             # Lakota, the Powder River and Black Hills
            "siouan": [(1677, 1066), (1661, 1012), (1712, 1113), (1614, 1020), (1658, 1095)],  # Crow, Arapaho, Cheyenne
        },
        "convert": {
            "siouan": {"dakota": 0.2},
        },
    },
    "STATE_NORTH_DAKOTA": {
        "sections": {
            # Assiniboine, Hidatsa and Mandan in the north-west, joining the Sioux lands in Montana
            "siouan": [(1734, 917), (1763, 933), (1785, 915), (1750, 905)],
            # the south-west (joining South Dakota and south-east Montana), the Missouri and the east
            "dakota": [(1753, 953), (1740, 973), (1798, 956), (1845, 954), (1887, 954), (1839, 919),
                       (1881, 925)],
        },
    },
    "STATE_NEBRASKA": {
        "sections": {
            "dakota": {"owners": ["LKT"]},                                             # Lakota along the north
            "caddoan": {"owners": ["PWN"]},                                            # the Pawnee on the Platte and Loup
            "siouan": [(1910, 1110), (1895, 1122), (1914, 1126), (1879, 1090)],       # Omaha, Otoe and Ponca
        },
    },
    "STATE_KANSAS": {
        "sections": {
            "caddoan": {"owners": ["PWN"]},                                            # Pawnee country on the Republican
            "comanche": {"owners": ["COM"]},                                           # Comancheria south of the Arkansas
            "siouan": [(1918, 1169), (1939, 1168), (1928, 1214), (1912, 1192), (1870, 1200), (1840, 1195), (1800, 1185)],  # Kansa, Osage, the plains
        },
        "convert": {
            "siouan": {"comanche": 0.15},
        },
    },
    "STATE_MINNESOTA": {
        "sections": {
            "dakota": {"owners": ["LKT"], "anchors": [(1968, 1009), (1953, 1031)]},  # the Dakota west of the Mississippi
            "algonquian": {"owners": ["USA"]},                                         # Ojibwe country east of it
        },
    },
    "STATE_WISCONSIN": {
        "sections": {
            "yankee": [(2089, 1063), (2056, 1062), (2085, 1023), (2065, 1072), (2015, 1042), (2017, 1062),
                       (2075, 1037)],
            "algonquian": [(1992, 960), (2041, 981), (2049, 1010), (2007, 1014), (2071, 1012), (2018, 964),
                           (2053, 992), (2006, 980)],                                # Ojibwe and Menominee
        },
    },
    "STATE_MICHIGAN": {
        "sections": {
            "yankee": [(2197, 1083), (2163, 1072), (2138, 1066), (2141, 1084), (2175, 1053), (2210, 1066),
                       (2176, 1048), (2125, 1058)],                                  # the southern Lower Peninsula
            "algonquian": [(2137, 1016), (2185, 1008), (2158, 986), (2095, 966), (2162, 968), (2104, 988),
                           (2069, 950), (2082, 986), (2143, 1030), (2120, 1038)],    # the north and the Upper Peninsula
        },
        "pops": {
            "siouan": ["algonquian"],
        },
    },
    "STATE_IOWA": {
        "sections": {
            "yankee": [(2028, 1077), (2031, 1104), (2020, 1123), (2025, 1092)],      # the Black Hawk Purchase strip
            "dakota": [(1901, 1077), (1929, 1052), (1950, 1077), (1964, 1101), (1947, 1116), (1971, 1059), (1991, 1100)],
        },
        "pops": {
            "algonquian": ["dakota"],            # Sauk and Meskwaki
        },
    },
    "STATE_UTAH": {
        "sections": {
            "navajo": [(1592, 1222), (1604, 1214), (1606, 1206)],                    # the San Juan country
            "paiute": [(1551, 1122), (1537, 1220), (1557, 1202), (1606, 1131), (1605, 1181)],  # Ute and Paiute
        },
    },
    "STATE_CALIFORNIA": {
        "sections": {
            "mexican": {"pocket": [(1402, 1297, 6), (1318, 1232, 3)]},   # Los Angeles and Monterey                                 # Los Angeles and the missions
            "hokan": [(1307, 1202)],
        },
    },
    "STATE_ARIZONA": {
        "sections": {
            "pueblo": {"pocket": [(1580, 1251, 3)]},                                  # the Hopi mesas
            "navajo": [(1616, 1256), (1566, 1245), (1604, 1243), (1588, 1229), (1590, 1275)],
            "apache": [(1594, 1302), (1582, 1314), (1608, 1347), (1563, 1292)],
            "oodham": [(1569, 1343), (1549, 1315), (1548, 1350), (1526, 1338), (1486, 1330)],  # with Yuma
            "paiute": [(1525, 1229), (1501, 1268), (1532, 1242), (1494, 1294), (1536, 1284)],  # Paiute, Hualapai, Yavapai
        },
        "pops": {
            "mexican": ["oodham"],               # Tucson and Tubac
        },
    },
    "STATE_NEW_MEXICO": {
        "sections": {
            "apache": {"provinces": ["x0DAC3E"],                                       # the Jicarilla province
                       "anchors": [(1690, 1319), (1634, 1325), (1643, 1341), (1666, 1340), (1718, 1313), (1725, 1337),
                                   (1650, 1310)]},                                    # Mescalero, Gila and Mimbres
            "comanche": {"owners": ["COM"]},                                           # Comancheria, the eastern plains
            "navajo": {"owners": ["NVJ"], "anchors": [(1635, 1229), (1623, 1259)]},  # Dinetah
            # the Rio Grande pueblos from Taos to Socorro, and Acoma, Laguna and Zuni
            "pueblo": [(1695, 1237), (1687, 1255), (1678, 1268), (1670, 1282), (1666, 1298), (1649, 1273), (1620, 1271),
                       (1703, 1258)],
        },
        "pops": {
            "paiute": ["navajo"],                # the Ute border
            "mexican": ["pueblo", "navajo", "apache", "comanche"],   # spread over every section
        },
        "convert": {
            "siouan": "comanche",
        },
    },
    "STATE_COLORADO": {
        "sections": {
            "apache": {"provinces": ["xB1E3F4"], "owners": ["MEX"]},                  # the San Luis valley and the south
            "paiute": {"owners": ["UTE"]},                                             # the Ute
            "siouan": {"owners": ["ARP", "USA"]},                                      # Arapaho and Cheyenne
        },
        "pops": {
            "mexican": ["apache"],
            "yankee": ["siouan"],
        },
    },
    "STATE_TEXAS": {
        "sections": {
            "mexican": {"pocket": [(1854, 1409, 6)]},                                 # San Antonio de Bexar
            # Austin's colony and east Texas: the Brazos, Colorado and Trinity, Galveston to Nacogdoches
            "dixie": [(1942, 1357), (1924, 1364), (1922, 1378), (1925, 1401), (1920, 1418), (1909, 1400),
                      (1872, 1389), (1954, 1393), (1887, 1423)],
            "caddoan": [(1928, 1339), (1956, 1312), (1923, 1306), (1894, 1328), (1887, 1318), (1882, 1329),
                        (1886, 1358)],                                               # Caddo and Wichita
            "comanche": {"owners": ["COM"], "anchors": [(1779, 1308), (1780, 1268), (1827, 1336), (1811, 1360), (1773, 1347), (1817, 1287),
                         (1844, 1354)]},                                              # Comancheria
            "apache": [(1746, 1412), (1799, 1410), (1824, 1414), (1840, 1394), (1829, 1454), (1873, 1490), (1672, 1353),
                       (1741, 1361), (1755, 1380)],                                  # Lipan and Mescalero, with the Trans-Pecos
        },
        "pops": {
            "afro_american": ["dixie"],
            "siouan": ["comanche"],              # Kiowa, allied with the Comanche
        },
        "convert": {
            "oodham": "apache",                  # the Trans-Pecos peoples were Apache, not O'odham
        },
    },
    "STATE_OKLAHOMA": {
        "sections": {
            "cherokee": {"owners": ["SEQ"]},                                           # the Five Tribes in Indian Territory
            "caddoan": [(1845, 1238), (1850, 1258), (1858, 1283), (1840, 1282)],      # Wichita, by the Wichita mountains
            "comanche": [(1790, 1240), (1770, 1232), (1815, 1262), (1800, 1285)],     # Comanche and Kiowa, the west
        },
        "pops": {
            "afro_american": ["cherokee"],
        },
        "convert": {
            "siouan": "comanche",                # Kiowa, allied with the Comanche
        },
    },

    # ---------------------------------------------------------------- the border states and the South
    "STATE_MISSOURI": {
        "sections": {
            # north of the Missouri, St Louis and Hermann
            "yankee": [(2042, 1180), (2015, 1152), (1988, 1139), (1937, 1150), (1966, 1149), (1944, 1168),
                       (2014, 1178)],
            # Little Dixie, the Ozarks and the Bootheel
            "dixie": [(1986, 1167), (1994, 1172), (1998, 1182), (1974, 1178), (1973, 1217), (1946, 1220),
                      (2007, 1198), (2058, 1215), (2054, 1238)],
        },
        "pops": {
            "afro_american": ["dixie"],
            "cajun": ["dixie"],
        },
    },
    "STATE_KENTUCKY": {
        "sections": {
            # the Ohio River towns: Louisville, Covington, Maysville, Owensboro, Ashland
            "yankee": [(2141, 1191), (2168, 1169), (2185, 1181), (2111, 1203), (2100, 1201), (2209, 1185),
                       (2122, 1197), (2132, 1195), (2150, 1186), (2158, 1180), (2176, 1175)],
            # the Bluegrass, the Pennyroyal, the Purchase and Appalachia
            "dixie": [(2169, 1198), (2126, 1223), (2078, 1221), (2103, 1226), (2198, 1217),
                      (2167, 1221)],
        },
        "pops": {
            "afro_american": ["dixie"],
        },
    },
    # The Black Belt: one band of Afro-American land from Southside Virginia through the Carolina
    # and Georgia plantation country, the Alabama Black Belt and the Mississippi Delta, to the
    # Arkansas and Louisiana river country (and Middle Florida). Most Afro-Americans move there.
    "STATE_NORTH_CAROLINA": {
        "sections": {
            "afro_american": [(2335, 1272), (2316, 1294), (2294, 1273)],             # New Bern, Wilmington, the Cape Fear
            "dixie": [(2299, 1255), (2274, 1247), (2251, 1268), (2213, 1259), (2322, 1242), (2310, 1239),
                      (2324, 1250), (2344, 1248)],                                   # the north, the Piedmont and the mountains
        },
        "pops": {
            "afro_american": {"afro_american": 0.8, "dixie": 0.2},
        },
    },
    "STATE_SOUTH_CAROLINA": {
        "sections": {
            "afro_american": [(2272, 1329), (2256, 1337), (2251, 1311), (2247, 1299), (2286, 1315),
                              (2263, 1301), (2275, 1294), (2227, 1304)],             # Lowcountry and Midlands
            "dixie": [(2217, 1278), (2227, 1275), (2211, 1286), (2247, 1276), (2217, 1294)],  # the Upcountry
        },
        "pops": {
            "afro_american": {"afro_american": 0.8, "dixie": 0.2},
            "cherokee": ["dixie"],
        },
    },
    "STATE_GEORGIA": {
        "sections": {
            "afro_american": {"pocket": [(2158, 1330, 3)], "anchors": [(2227, 1312), (2209, 1305), (2199, 1321), (2190, 1327), (2177, 1346),
                              (2178, 1358), (2160, 1336), (2159, 1322), (2182, 1375), (2246, 1346)]},  # the Chattahoochee side joins Alabama's belt
            "dixie": [(2173, 1305), (2195, 1300), (2156, 1292), (2160, 1279), (2218, 1367), (2198, 1376),
                      (2206, 1335), (2231, 1337), (2237, 1368)],                     # north Georgia and the wiregrass
        },
        "pops": {
            "afro_american": {"afro_american": 0.8, "dixie": 0.2},
        },
    },
    "STATE_ALABAMA": {
        "sections": {
            "afro_american": {"pocket": [(2150, 1338, 3)], "anchors": [(2130, 1338), (2114, 1338), (2096, 1335), (2156, 1350), (2144, 1337),
                              (2088, 1333), (2151, 1332)]},                           # the Black Belt
            "dixie": [(2119, 1310), (2124, 1280), (2091, 1379), (2151, 1366), (2102, 1318), (2137, 1298),
                      (2099, 1278), (2141, 1307), (2126, 1364)],
        },
        "pops": {
            "afro_american": {"afro_american": 0.8, "dixie": 0.2},
        },
    },
    "STATE_MISSISSIPPI": {
        "sections": {
            # the black prairie, across the middle to the Delta and the river down to Natchez
            "afro_american": [(2083, 1311), (2080, 1320), (2074, 1312), (2057, 1321), (2047, 1332),
                              (2039, 1327), (2043, 1340), (2043, 1310), (2035, 1293), (2024, 1313),
                              (2028, 1339), (2016, 1358), (2018, 1369), (2039, 1281)],
            "dixie": {"provinces": ["x861CB7"], "anchors": [(2077, 1292), (2058, 1289), (2077, 1339), (2063, 1363), (2067, 1386)]},
        },
        "pops": {
            "afro_american": {"afro_american": 0.8, "dixie": 0.2},
        },
    },
    "STATE_ARKANSAS": {
        "sections": {
            "cherokee": [(1954, 1246), (1949, 1263), (1977, 1266), (1978, 1242)],    # the Arkansas valley, north-west
            "afro_american": [(2034, 1285), (2019, 1315), (2013, 1286), (2003, 1292), (2043, 1270),
                              (2007, 1307)],                                         # the Delta
            "dixie": [(1996, 1279), (2032, 1252), (1988, 1318), (1957, 1312), (1979, 1286), (2011, 1254)],
        },
        "pops": {
            "afro_american": {"afro_american": 0.8, "dixie": 0.2},
            "cajun": ["dixie"],
        },
    },
    "STATE_LOUISIANA": {
        "sections": {
            # New Orleans, the lower river and the bayous west to Acadiana
            "cajun": [(2045, 1396), (2030, 1405), (2028, 1400), (2056, 1409), (2001, 1390), (2000, 1383)],
            "afro_american": [(2021, 1328), (2018, 1350), (2010, 1340)],             # the north-east river parishes
            "dixie": [(1963, 1335), (1992, 1364), (2000, 1335), (1978, 1353), (1988, 1335), (2020, 1384),
                      (2052, 1389), (2037, 1383), (1974, 1390)],
        },
        "pops": {
            "afro_american": {"afro_american": 0.6, "dixie": 0.4},
            "afro_antillean": ["cajun"],
        },
    },
    "STATE_FLORIDA": {
        "sections": {
            # the Seminole country of the Second Seminole War: the peninsula from the Withlacoochee south
            "muskogean": {"owners": ["SML"], "anchors": [(2223, 1418), (2232, 1438), (2245, 1458), (2255, 1478),
                                                         (2262, 1495), (2215, 1445)]},
            "dixie": [(2109, 1385), (2150, 1385), (2234, 1388), (2219, 1404), (2195, 1384)],  # north Florida and the panhandle
        },
    },

    # ---------------------------------------------------------------- Mexico
    "STATE_SONORA": {
        "sections": {
            # the Pimeria Alta: the north-west desert and the border
            "oodham": {"provinces": ["xE9BBD3", "xBB07D6", "x0F641B", "x8BD05C"], "anchors": [(1495, 1350), (1520, 1365), (1545, 1380), (1567, 1372), (1540, 1400)]},
            "mexican": {"provinces": ["x54B1CE", "x575437", "xE8078D", "x2DAABF", "x7036C3", "x4271A2"], "anchors": [(1575, 1426), (1570, 1444), (1597, 1471), (1586, 1412), (1610, 1422), (1603, 1375),
                        (1610, 1450)]},
        },
    },
    "STATE_CHIHUAHUA": {
        "sections": {
            "apache": [(1620, 1370), (1635, 1380), (1645, 1365), (1625, 1395)],      # Janos and Casas Grandes
            "oodham": [(1625, 1460), (1640, 1475), (1650, 1490), (1615, 1445)],      # Raramuri of the Sierra Madre
            "mexican": [(1667, 1364), (1680, 1425), (1702, 1470), (1710, 1440), (1720, 1410), (1690, 1395),
                        (1660, 1445), (1725, 1480), (1695, 1495)],
        },
    },
    "STATE_RIO_GRANDE": {   # Coahuila, Nuevo Leon, Tamaulipas
        "sections": {
            "apache": [(1790, 1425), (1770, 1445), (1748, 1432)],                    # the Lipan, northern Coahuila on the Rio Grande
            "mexican": [(1807, 1498), (1869, 1503), (1865, 1592), (1841, 1542), (1831, 1462), (1799, 1511), (1750, 1490)],
        },
        "pops": {
            "afro_caribeno": ["mexican"],
        },
        "convert": {
            # the Coahuiltecan peoples were mostly absorbed by 1836; the free remainder were Lipan Apache
            "oodham": {"apache": 0.25, "mexican": 0.75},
        },
    },
    "STATE_JALISCO": {      # Jalisco, Nayarit, Colima and western Michoacan
        "sections": {
            "oodham": [(1700, 1572), (1718, 1578), (1735, 1585)],                     # Huichol and Cora sierra
            "mexican": [(1696, 1600), (1702, 1621), (1745, 1622), (1773, 1605), (1724, 1663), (1760, 1650),
                        (1790, 1660), (1805, 1670), (1750, 1600), (1740, 1640)],
        },
    },
    "STATE_BAJIO": {
        "sections": {
            "tarascan": [(1783, 1640), (1795, 1632)],                                # the Purepecha of Morelia and Patzcuaro
            "nahua": {"pocket": [(1845, 1600, 4)]},                                   # the Huasteca potosina
            "mexican": [(1800, 1609), (1814, 1609), (1824, 1595), (1790, 1590), (1800, 1560), (1815, 1545),
                        (1785, 1575), (1825, 1575), (1820, 1625)],                   # Guanajuato, Queretaro, San Luis Potosi
        },
        "pops": {
            "afro_caribeno": ["mexican"],
        },
    },
    "STATE_MEXICO": {
        "sections": {
            "nahua": [(1835, 1625), (1850, 1622), (1862, 1635), (1820, 1632), (1840, 1678)],  # Hidalgo, the Puebla sierra, Morelos
            "mexican": [(1825, 1648), (1838, 1652), (1856, 1651), (1875, 1665), (1815, 1660)],  # the valley of Mexico, Puebla
            "mixtec": [(1868, 1683), (1885, 1680), (1855, 1692)],                    # the Mixteca poblana
        },
        "pops": {
            "afro_caribeno": ["mexican"],
        },
        "convert": {
            "zapotec": "mixtec",                 # southern Puebla is the Mixteca; the Zapotecs lived in Oaxaca
        },
    },
    "STATE_GUERRERO": {     # Guerrero and the Michoacan coast
        "sections": {
            "tarascan": [(1770, 1675), (1782, 1685)],                                # the Michoacan side
            "mexican": {"pocket": [(1824, 1715, 3)]},                                # Acapulco and the Costa Chica
            "nahua": [(1799, 1695), (1814, 1694), (1834, 1682), (1840, 1705)],       # the Guerrero highlands and La Montana
        },
        "pops": {
            "afro_caribeno": ["mexican"],
            "zapotec": ["nahua"],
        },
    },
    "STATE_OAXACA": {
        "sections": {
            "mexican": {"pocket": [(1882, 1713, 2)]},                                # Antequera (Oaxaca city)
            "mixtec": [(1850, 1690), (1858, 1696), (1865, 1715), (1855, 1720), (1870, 1690), (1872, 1728), (1878, 1700)],  # the Mixteca and its coast
            "zapotec": [(1893, 1712), (1900, 1700), (1900, 1733), (1922, 1728), (1945, 1720), (1960, 1725),
                        (1915, 1690)],                                               # the valleys, the Sierra, the Isthmus
        },
        "pops": {
            "afro_caribeno": ["mexican"],
            "nahua": ["zapotec"],
        },
        "convert": {
            "tarascan": "mixtec",                # vanilla's Oaxaca "Tarascans": the Purepecha only lived in Michoacan
        },
    },
    "STATE_YUCATAN": {
        "sections": {
            # the Maya were the large majority across the peninsula; Mexicans lived in Merida, Campeche and Tabasco
            "mexican": {"pocket": [(2061, 1619, 2), (2034, 1651, 2)], "anchors": [(2003, 1679), (2012, 1672)]},
            "mayan": [(2098, 1634), (2075, 1680), (2100, 1660), (2060, 1670), (2090, 1610), (2045, 1635), (2030, 1665)],
        },
        "pops": {
            "afro_caribeno": ["mexican"],
        },
    },
    "STATE_CHIAPAS": {
        "sections": {
            "central_american": {"owners": ["UCA"]},                                  # Soconusco, Central American until 1842
            "mexican": [(1972, 1710), (1963, 1728), (1965, 1700)],                   # Tuxtla and the coast
            "mayan": [(2000, 1715), (2015, 1730), (2025, 1705), (1995, 1735), (2005, 1700)],  # the highlands and the Lacandon
        },
    },

    # ---------------------------------------------------------------- Central America and the Guianas
    "STATE_GUATEMALA": {
        "sections": {
            "afro_caribbean": {"provinces": ["xD0B040", "x02073E", "x7D333F"]},   # Belize (British in vanilla)
            "mayan": [(2010, 1760), (2015, 1740), (2040, 1710), (2055, 1700), (2030, 1730), (2057, 1727),
                      (2005, 1775)],                                                # the highlands and Peten
            "central_american": {"provinces": ["x42124E", "xD030C0"], "anchors": [(2032, 1780), (2045, 1775), (2055, 1760), (2068, 1745), (2050, 1748)]},
        },
        "pops": {
            "british": ["afro_caribbean"],
        },
    },
    "STATE_NICARAGUA": {
        "sections": {
            # the Mosquito Coast: vanilla's Miskito (MKT) provinces and the rest of the Caribbean shore
            "miskito": {"provinces": ["x17F33B", "x6C22F2", "x59D231", "xAD9EE8"],
                        "anchors": [(2185, 1780), (2190, 1800), (2187, 1820), (2185, 1840), (2175, 1800)]},
            "central_american": [(2150, 1790), (2140, 1810), (2125, 1820), (2135, 1835), (2155, 1830), (2115, 1800),
                                 (2155, 1810)],
        },
        "pops": {
            "afro_caribbean": ["miskito"],
            "british": ["miskito"],
        },
    },
    "STATE_GUAYANA": {
        "sections": {
            # French Guiana (French in vanilla)
            "afro_antillean": {"provinces": ["x80C050", "x705AB9", "x439BC2", "x8C64ED", "x61BE2C", "xC591AC",
                                             "x049E29", "x20DD27", "xA082D3", "xF23696", "xF20136", "x148FB5",
                                             "x9F0090"]},
            "afro_caribbean": [(2725, 1925), (2770, 1945), (2815, 1965), (2860, 1985)],   # the plantation coast
            "amazonian": [(2740, 1995), (2790, 2030), (2840, 2050), (2760, 2060), (2720, 2030)],  # the interior: Arawak, Carib, Wapishana
        },
        "pops": {
            "french": ["afro_antillean"],
        },
    },

    # ---------------------------------------------------------------- Colombia and Ecuador
    "STATE_CAUCA": {
        "sections": {
            # Cali, Popayan, the Cauca valley and the Pacific coast
            "north_andean": [(2340, 2014), (2353, 2025), (2348, 2040), (2378, 2039), (2320, 2050), (2310, 2065),
                             (2332, 2067)],
            # Pasto and the southern highlands
            "quechua": {"provinces": ["x53873F", "xDFB23F", "xCCF8B8"], "anchors": [(2355, 2082), (2372, 2068), (2345, 2093), (2340, 2080)]},
        },
        "pops": {
            "afro_caribeno": ["north_andean"],
            "muisca": ["quechua"],
        },
    },
    "STATE_GUAVIARE": {
        "sections": {
            # the Llanos of Casanare, Arauca and Meta, below the Andes
            "north_andean": [(2420, 2011), (2440, 1985), (2480, 1965), (2530, 1960), (2551, 1967), (2400, 2025)],
            "amazonian": [(2452, 2060), (2500, 2050), (2520, 2100), (2450, 2120), (2420, 2080), (2480, 2160),
                          (2380, 2075), (2550, 2030)],
        },
        "pops": {
            "afro_caribeno": ["north_andean"],
        },
    },
    "STATE_ECUADOR": {
        "sections": {
            # the coast (Esmeraldas, Manabi, Guayaquil) and the Galapagos
            "north_andean": {"provinces": ["x4000D0", "x697D35", "x0582C9", "x755FE4", "x92111D", "x71A577"], "anchors": [(2265, 2090), (2260, 2115), (2258, 2140), (2273, 2161), (2270, 2180), (2280, 2100)]},
            # the Sierra and the Oriente
            "quechua": [(2302, 2101), (2298, 2084), (2301, 2146), (2289, 2170), (2295, 2200), (2330, 2110),
                        (2350, 2120), (2330, 2150), (2310, 2125)],
        },
        "pops": {
            "amazonian": ["quechua"],
            "afro_caribeno": ["north_andean"],
        },
    },

    # ---------------------------------------------------------------- the Southern Cone
    "STATE_PATAGONIA": {
        "sections": {
            "platinean": {"pocket": [(2655, 3092, 3)]},                               # Carmen de Patagones, the Rio Negro mouth
            "patagonian": [(2500, 3200)],
        },
    },
    "STATE_RIO_NEGRO": {    # "Mendoza" in game
        "sections": {
            "platinean": {"owners": ["ARG"]},                                          # Mendoza, San Juan, San Luis (Argentine, 1836)
            "patagonian": {"owners": ["PAT"]},                                         # beyond the frontier
        },
        "pops": {
            "afro_caribeno": ["platinean"],
        },
    },
    "STATE_LA_PAMPA": {     # "Cordoba" in game
        "sections": {
            "patagonian": {"pocket": [(2612, 2952, 7)]},                              # the southern pampa
            "platinean": [(2620, 2850)],
        },
    },
    "STATE_BUENOS_AIRES": {
        "sections": {
            "platinean": {"owners": ["ARG"]},                                          # Buenos Aires inside Rosas's frontier
            "patagonian": {"owners": ["PAT"]},                                         # the pampas beyond it
        },
    },
    "STATE_ARAUCANIA": {
        "sections": {
            "south_andean": {"owners": ["CHL"]},                                       # Chiloe and the Chilean forts
            "patagonian": {"owners": ["THL", "SLK"]},                                  # the free Mapuche, Tehuelche and Selk'nam
        },
    },
    "STATE_ANTOFAGASTA": {
        "sections": {
            "aimara": [(2522, 2623), (2538, 2628), (2550, 2650), (2530, 2660), (2545, 2610)],  # Atacama and the altiplano
            "south_andean": [(2503, 2624), (2501, 2651), (2495, 2700), (2510, 2685)],         # the coast and the south
        },
        "pops": {
            "quechua": ["aimara"],
            "afro_caribeno": ["south_andean"],
        },
    },
    "STATE_JUJUY": {
        "sections": {
            # the Chaco forest: Chiriguano at Yacuiba, Wichi and Toba east of Oran, unconquered in 1836
            "guarani": {"provinces": ["xC9249D", "x369CE3", "x3DEF82", "xB01D65", "xC3F7F6", "xE6ADAE", "x402B62",
                                      "x256EF2", "xEAB107", "x204070", "xC11533"]},
            "quechua": {"owners": ["BOL"]},                                            # the Puna and Tarija (Bolivian, 1836)
            "platinean": {"owners": ["ARG"]},                                          # Jujuy and Salta
        },
        "add_pops": {"guarani": 10000},                                                # vanilla has none here
    },
    "STATE_BAJO_PARAGUAY": {
        "sections": {
            "platinean": [(2792, 2698), (2800, 2720), (2826, 2732), (2810, 2680), (2780, 2710)],  # Asuncion and the river
            "guarani": [(2819, 2626), (2845, 2698), (2850, 2660), (2830, 2650), (2860, 2720)],
        },
        "pops": {
            "spanish": ["platinean"],
            "afro_caribeno": ["platinean"],
        },
    },
    "STATE_CHACO": {
        "sections": {
            "guarani": {"owners": ["GNI"]},                                            # the unconquered Gran Chaco
            "platinean": {"owners": ["ARG"]},
        },
        "pops": {
            "quechua": ["guarani"],
        },
    },
    "STATE_CORRIENTES": {
        "sections": {
            "guarani": [(2845, 2718), (2862, 2706), (2817, 2748), (2828, 2755)],     # Misiones and the old mission lands on the Uruguay
            "platinean": [(2765, 2760), (2759, 2775), (2745, 2805), (2785, 2770), (2800, 2775)],
        },
        "pops": {
            "afro_caribeno": ["platinean"],
        },
        "convert": {
            "brazilian": "guarani",              # vanilla's "Brazilians" here were the mission Guarani; no Brazilians settled
        },
    },
    "STATE_SANTA_FE": {
        "sections": {
            "guarani": {"owners": ["GNI"]},                                            # the Chaco fringe, the north
            "platinean": {"owners": ["ARG"]},
        },
    },
    "STATE_URUGUAY": {
        "sections": {
            "sulista": [(2800, 2830), (2830, 2830), (2860, 2850), (2840, 2840)],        # the north, by Rio Grande do Sul
            "platinean": [(2775, 2865), (2845, 2865), (2850, 2890), (2818, 2925), (2848, 2924), (2790, 2900)],
        },
        "convert": {
            "brazilian": "sulista",
        },
    },
    "STATE_RIO_GRANDE_DO_SUL": {
        "sections": {
            "afro_brazilian": {"pocket": [(2905, 2868, 3)]},                           # the Pelotas charqueadas
            "guarani": [(2840, 2760), (2860, 2770)],                      # the Missoes
            "sulista": [(2890, 2760), (2925, 2775), (2890, 2793), (2940, 2805), (2900, 2830), (2880, 2815), (2830, 2790)],
        },
        "pops": {
            "afro_brazilian": {"afro_brazilian": 0.5, "sulista": 0.5},
        },
    },
    "STATE_PARANA": {
        "sections": {
            "paulista": [(2916, 2636), (2940, 2650), (2925, 2665)],                  # Castro, Ponta Grossa, the Campos Gerais
            "sulista": [(2930, 2705), (2950, 2690), (2945, 2715)],                   # Curitiba and Paranagua
            "guarani": [(2860, 2660), (2865, 2700), (2880, 2680), (2875, 2640)],     # Guarapuava and the forests to the Parana
        },
        "pops": {
            "afro_brazilian": ["paulista", "sulista"],
        },
        "add_pops": {
            "guarani": 10000,                    # the Kaingang and Guarani, absent from vanilla
        },
    },

    # ---------------------------------------------------------------- Brazil
    "STATE_MATO_GROSSO": {
        "sections": {
            "paulista": {"pocket": [(2825, 2465, 6)]},                               # Cuiaba, the only real settlement
            "guarani": {"owners": ["PRG"], "anchors": [(2780, 2560), (2800, 2600), (2760, 2530), (2840, 2620), (2870, 2600)]},  # Guaicuru and Terena, the south
            "amazonian": [(2650, 2310), (2720, 2320), (2800, 2320), (2880, 2320), (2920, 2400), (2900, 2470), (2700, 2420),
                          (2740, 2470), (2930, 2530)],                               # Paresi, Bororo, Xavante and the rest
        },
        "pops": {
            "afro_brazilian": ["paulista"],
            "platinean": ["guarani"],
            "quechua": ["amazonian"],
            "south_andean": ["amazonian"],
        },
    },
    "STATE_GOIAS": {
        "sections": {
            # the Araguaia and the north-west: Karaja, Xavante, Kayapo and other Ge peoples
            "amazonian": [(2955, 2300), (2960, 2380), (2955, 2440), (2980, 2330), (2975, 2270)],
            "nordestino": [(3010, 2290), (3020, 2350), (3000, 2400), (3030, 2420)],  # cattle settlers up the Tocantins
            "afro_brazilian": [(2975, 2475), (3000, 2490), (3020, 2460), (2990, 2520)],  # the mining towns: Vila Boa, Meia Ponte
        },
        "pops": {
            "tupinamba": ["amazonian"],
        },
        "add_pops": {
            "amazonian": 20000,                  # vanilla has no Ge peoples here
        },
    },
    # The north-east: Afro-Brazilians on the plantation coast, Nordestinos in the sertao
    # (Amazonic peoples in western Maranhao). The coastal Tupi mission villages were Portuguese-speaking
    # caboclo towns by 1836, so their pops go to the Nordestinos; the only free Tupi land left was the
    # Pindare-Gurupi forest of the Guajajara, Tembe and Ka'apor, across the Para-Maranhao border.
    "STATE_BAHIA": {
        "sections": {
            "afro_brazilian": [(3200, 2420), (3207, 2440), (3220, 2380), (3200, 2480), (3190, 2510)],  # the Reconcavo and the coast
            "nordestino": [(3080, 2385), (3060, 2340), (3120, 2350), (3100, 2450), (3130, 2420), (3150, 2500)],
        },
    },
    "STATE_PERNAMBUCO": {
        "sections": {
            "afro_brazilian": [(3280, 2300), (3270, 2330), (3285, 2320), (3250, 2345)],  # the zona da mata, Recife
            "nordestino": [(3190, 2320), (3220, 2310), (3230, 2340), (3180, 2290)],
        },
        "pops": {
            "tupinamba": ["nordestino"],     # Directorate villages, assimilated caboclos by 1836
        },
    },
    "STATE_PARAIBA": {
        "sections": {
            "afro_brazilian": [(3290, 2265), (3275, 2268)],
            "nordestino": [(3230, 2265), (3250, 2262)],
        },
        "pops": {
            "tupinamba": ["nordestino"],     # Directorate villages, assimilated caboclos by 1836
        },
    },
    "STATE_RIO_GRANDE_DO_NORTE": {
        "sections": {
            "afro_brazilian": [(3285, 2240)],
            "nordestino": [(3245, 2235), (3260, 2235)],
        },
        "pops": {
            "tupinamba": ["nordestino"],     # Directorate villages, assimilated caboclos by 1836
        },
    },
    "STATE_CEARA": {
        "sections": {
            "afro_brazilian": [(3205, 2185), (3225, 2195), (3180, 2185)],             # Fortaleza and the coast
            "nordestino": [(3190, 2230), (3210, 2250), (3175, 2215), (3220, 2225)],
        },
        "pops": {
            "tupinamba": ["nordestino"],     # Directorate villages, assimilated caboclos by 1836
        },
    },
    "STATE_PIAUI": {
        "sections": {
            "afro_brazilian": [(3110, 2190), (3120, 2220), (3100, 2250)],             # the lower Parnaiba, Teresina
            "nordestino": [(3090, 2290), (3130, 2300), (3070, 2330), (3140, 2260)],
        },
        "pops": {
            "tupinamba": ["nordestino"],         # no indigenous enclave survived in Piaui by 1836
        },
    },
    "STATE_MARANHAO": {
        "sections": {
            "tupinamba": {"pocket": [(3030, 2215, 2), (3025, 2203, 2)], "provinces": ["x80C250", "x90FE1E", "x424458", "x0E45FF", "x4081F6"]},   # the Guajajara of the Pindare
            "afro_brazilian": {"provinces": ["x2EABC5"], "anchors": [(3060, 2150), (3080, 2170), (3100, 2200), (3070, 2210)]},  # Sao Luis and the Itapecuru
            "amazonic": [(3030, 2230), (3040, 2280), (3060, 2310), (3090, 2270)],
        },
    },
    "STATE_PARA": {
        "sections": {
            "tupinamba": [(3025, 2175), (3020, 2195)],                                # the Tembe and Ka'apor of the Gurupi
            # Belem, the lower Amazon and Santarem
            "amazonic": [(2985, 2146), (2910, 2118), (2930, 2098), (2840, 2160), (2960, 2200), (2920, 2280),
                         (3020, 2290), (2790, 2150)],
            # Amapa by the Guianas, and the forest south of the river
            "amazonian": [(2790, 2055), (2850, 2050), (2942, 2057), (2800, 2250), (2850, 2290), (2780, 2190)],
        },
        "pops": {
            "afro_brazilian": ["amazonic"],
            "french": ["amazonian"],
        },
    },
    "STATE_AMAZONAS": {
        "sections": {
            "amazonic": {"pocket": [(2770, 2150, 8)]},                                # the river, joining Para's
            "amazonian": [(2600, 2150)],
        },
        "pops": {
            "afro_brazilian": ["amazonic"],
        },
    },

    # ---------------------------------------------------------------- Peru and Bolivia
    # The map squeezes the Andes: Huanuco, Huancayo and Ayacucho sit two or three provinces from the sea,
    # so the creole/mestizo South Andeans hold only the coastal provinces and coastal cities.
    "STATE_CAJAMARCA": {
        "sections": {
            "amazonian": {"terrain": ["jungle"]},                                     # the montana: Ashaninka and others
            # the coast from Tumbes to Trujillo, and the Piura and Lambayeque desert behind it
            "south_andean": {"provinces": ["x2A7F60", "x4CD5E4", "x3EA1E4", "xC000D0", "x08FB24", "xF91A3D", "x5C955D",
                                           "x2E0608", "x4080D0"],
                             "anchors": [(2260, 2235), (2265, 2215), (2250, 2205)]},
            "quechua": {"provinces": ["xE709F8", "xAD65A3", "x8170A2", "x1D15F7"], "anchors": [(2311, 2267), (2340, 2238), (2370, 2235), (2330, 2280), (2350, 2260)]},
        },
        "pops": {
            "afro_caribeno": ["south_andean"],
        },
    },
    "STATE_LIMA": {
        "sections": {
            # the montana, and the Gran Pajonal and Chanchamayo, Ashaninka land until the 1840s
            "amazonian": {"terrain": ["jungle"],
                          "provinces": ["x88CDF0", "x6EB212", "x99E70D", "x48284E", "x64989F", "xF2A18E", "xCF5BB8", "xDEA3E2", "xA4735B", "xE69BC9"]},
            "south_andean": {"provinces": ["x5E4494", "x91B0BF", "x187234", "x20C0B0", "x6BEF27", "x928ED8", "x60C030",
                                           "xD3F539", "x32863F", "x25CF2A", "x05FB9B"]},  # Lima, Callao and the coast
            # Huanuco, Huaraz, Cerro de Pasco, Tarma and Huancayo
            "quechua": [(2353, 2325), (2377, 2372), (2330, 2350), (2360, 2300), (2420, 2390), (2380, 2350), (2340, 2330), (2395, 2365)],
        },
        "pops": {
            "afro_caribeno": ["south_andean"],
        },
    },
    "STATE_ICA": {
        "sections": {
            # the montana, Puerto Maldonado and the Madre de Dios
            "amazonian": {"terrain": ["jungle"], "provinces": ["xBDFBD1", "x7DD2F8", "x1F2F47", "xF0A4FE", "xD54205", "x3F9FD5"]},
            "south_andean": {"provinces": ["xE5E702", "xB0BAC0", "x6040B0", "xDF00B0"]},  # Pisco, Ica and Nazca
            # vanilla's Iquicha: the Quechua peasants of Huanta, self-ruled until 1839; Ayacucho, Cuzco
            "quechua": {"owners": ["IQU"], "anchors": [(2460, 2414), (2411, 2399), (2490, 2420), (2430, 2440), (2440, 2370), (2480, 2400)]},
        },
        "pops": {
            "afro_caribeno": ["south_andean"],
        },
    },
    "STATE_LA_PAZ": {
        "sections": {
            "south_andean": {"pocket": [(2549, 2476, 3)]},                                # La Paz city
            # the altiplano, and the Yungas below La Paz
            "aimara": {"provinces": ["x22BE37", "x4B6AB8"], "anchors": [(2530, 2470), (2536, 2505), (2545, 2440), (2525, 2490)]},
            # the Beni: the Moxos missions at Trinidad, Caupolican, and the Yuracare forest of the Chapare
            "amazonian": {"provinces": ["xFBAC56", "xB4F357", "x0D584B", "xE74282", "x959B26", "x131739", "x4758AE", "x95A83A",
                                        "x46BCB9", "x931FDA", "x4721A4", "x2CBF49", "x12108F", "x84F56A"],
                          "anchors": [(2580, 2360), (2620, 2380), (2660, 2400), (2560, 2410), (2540, 2345), (2650, 2440)]},
            "quechua": [(2591, 2505), (2578, 2478), (2600, 2495), (2575, 2515), (2610, 2515)],  # the Cochabamba valleys
        },
        "pops": {
            "afro_caribeno": ["aimara"],                                              # the Afro-Bolivians of the Yungas
        },
    },
    "STATE_AREQUIPA": {
        "sections": {
            # Arequipa city and the coast from Camana to Tacna, joining Arica's
            "south_andean": {"provinces": ["x7C1054", "xF6869A", "xD66487", "xDFC0B0", "x67EC55", "x007035", "xC72B01"]},
            "aimara": [(2497, 2461), (2500, 2480), (2510, 2470), (2520, 2450), (2495, 2495)],   # Puno and the lake
            "quechua": [(2460, 2440), (2480, 2420), (2500, 2410), (2450, 2460)],
        },
        "pops": {
            "afro_caribeno": ["south_andean"],
        },
    },
    "STATE_SANTA_CRUZ": {
        "sections": {
            "south_andean": {"pocket": [(2655, 2503, 5)]},                           # Santa Cruz de la Sierra
            # the Chiquitos and Moxos missions, and the Yuracare forest towards Cochabamba
            "amazonian": {"provinces": ["xE715DC", "x415E16", "x15042F", "x6FC251", "x6A5C0E"],
                          "anchors": [(2720, 2470), (2760, 2500), (2740, 2540), (2690, 2440), (2660, 2430)]},
            "quechua": [(2595, 2520), (2600, 2510), (2605, 2550), (2615, 2590), (2630, 2540)],  # Vallegrande, Mizque, Tomina
            "guarani": [(2655, 2585), (2700, 2595), (2740, 2585), (2680, 2565)],     # the Chiriguano Cordillera
        },
    },
    "STATE_POTOSI": {
        "sections": {
            "aimara": {"provinces": ["x97595D"], "anchors": [(2540, 2520), (2540, 2545), (2545, 2580), (2555, 2605)]},  # Oruro and the Uyuni altiplano
            "quechua": [(2585, 2515), (2595, 2540), (2600, 2575), (2610, 2605)],     # Potosi and Chuquisaca
        },
        "pops": {
            "south_andean": ["quechua"],
        },
    },
    "STATE_TARAPACA": {
        "sections": {
            "south_andean": [(2500, 2518), (2500, 2550), (2500, 2580)],               # Arica, Iquique
            "aimara": [(2520, 2530), (2520, 2560), (2522, 2590)],
        },
        "pops": {
            "afro_caribeno": ["south_andean"],
        },
    },

    # ---------------------------------------------------------------- the Caribbean
    # Cuba: the slave sugar belt from Havana's hinterland through Matanzas, Colon, Cienfuegos and Trinidad
    # is Afro-Caribeno; the creole tobacco and cattle land is Caribeno. A quarter of the Afro-Caribenos
    # (the free people of colour and town slaves) live in the Caribeno towns.
    "STATE_WESTERN_CUBA": {
        "sections": {
            # Vuelta Abajo (Canarian tobacco farmers), Havana and the Isle of Pines
            "caribeno": {"provinces": ["xB325C7", "x61FC10", "xFCDEED", "xF3F2C9"]},
            "afro_caribeno": {"provinces": ["xDCAB5D", "x4DD008"]},                 # the Guines-Matanzas sugar belt
        },
        "pops": {
            "afro_caribeno": {"afro_caribeno": 0.75, "caribeno": 0.25},
            "spanish": ["caribeno"], "galician": ["caribeno"], "basque": ["caribeno"], "catalan": ["caribeno"],
        },
    },
    "STATE_CENTRAL_CUBA": {
        "sections": {
            "afro_caribeno": {"provinces": ["xC3EB7D", "xFE4123", "x58C211", "xA70607"]},  # Colon, Sagua, Cienfuegos, the Trinidad valley
            # Villa Clara, Remedios, Sancti Spiritus, Ciego de Avila and Puerto Principe: the creole cattle country
            "caribeno": {"provinces": ["x20EFEA", "xC464AE", "xEBE1C7", "x9957D8", "x152D1C", "xD810EC"]},
        },
        "pops": {
            "afro_caribeno": {"afro_caribeno": 0.75, "caribeno": 0.25},
            "spanish": ["caribeno"],
        },
    },
    "STATE_EASTERN_CUBA": {
        "sections": {
            "caribeno": [(2345, 1628), (2362, 1621), (2339, 1637)],                   # Bayamo, Holguin and Manzanillo
            # Santiago's free coloured majority and the French coffee estates of Guantanamo and the Sierra
            "afro_caribeno": [(2382, 1641), (2398, 1640)],
        },
        "pops": {
            "spanish": ["caribeno"],
        },
    },
    # The West Indies by vanilla's colonial owners: British and Danish islands to the Afro-Caribbeans,
    # French to the Afro-Antilleans, Dutch to the Afro-Brazilians, Venezuelan (Spanish) to the Afro-Caribenos.
    "STATE_WEST_INDIES": {
        "sections": {
            "afro_caribbean": {"provinces": ["x30F080", "x335389", "x89337A", "x445B6C", "x5299CA", "x70F001",
                                             "xF0F001", "x707080", "xD496B1", "x446C63", "x606060", "x89334D"]},
            "afro_antillean": {"provinces": ["x33895B", "x9C52CA"]},
            "afro_brazilian": {"provinces": ["xB03080", "xECC061", "x1D9B6B"]},
            "afro_caribeno": {"provinces": ["xF07001"]},
        },
        "pops": {
            "british": ["afro_caribbean"], "danish": ["afro_caribbean"],
            "french": ["afro_antillean"],
            "dutch": ["afro_brazilian"],
            "sephardic": ["afro_caribeno"], "north_andean": ["afro_caribeno"],
        },
    },

    # ---------------------------------------------------------------- Europe: the north
    # Finnskogen: the Forest Finns of the Varmland-Solor border, still Finnish-speaking in 1836
    "STATE_EASTERN_NORWAY": {
        "sections": {
            "finnish": {"provinces": ["x673DA2"]},
            "norwegian": [(4340, 555), (4328, 511), (4364, 526)],
        },
    },
    "STATE_SVEALAND": {
        "sections": {
            "finnish": {"provinces": ["xE7A6D6"]},
            "swedish": [(4506, 555), (4442, 525), (4412, 555)],
        },
        "pops": {
            "finnish": {"finnish": 0.3, "swedish": 0.7},    # most of vanilla's Finns were Stockholm's
        },
    },
    "STATE_NORTHERN_NORWAY": {
        "sections": {
            "sami": [(4560, 150), (4610, 140), (4640, 160), (4580, 180), (4540, 190), (4515, 192),
                     (4495, 222)],                                                     # Finnmark and inner Troms
            "norwegian": [(4470, 240), (4420, 300), (4380, 370), (4350, 420)],
        },
        "pops": {
            "finnish": ["sami"],                 # the Kvens
        },
    },
    "STATE_NORRLAND": {
        "sections": {
            # the Torne valley (Pajala, Overtornea, Haparanda), Finnish-speaking, with the Tornedalen Finns
            "finnish": {"provinces": ["xB08854", "x17C5B9", "x0B3385", "x1B9E26", "xD30875", "xB0CD27"]},
            "sami": [(4450, 260), (4500, 240), (4560, 250), (4600, 240), (4420, 300), (4480, 300)],   # Lappland
            "swedish": [(4598, 333), (4560, 360), (4500, 400), (4440, 435), (4482, 465), (4482, 495), (4420, 420)],
        },
    },
    "STATE_KOLA": {
        "sections": {
            # Kola on the Murmansk fjord, and the Pomor villages of the Tersky coast on the White Sea
            "russian": {"pocket": [(4857, 223, 4)],
                        "provinces": ["x96AD41", "x5FEE86", "x8A9DB3", "x524940", "xA09A15", "xA1F95E", "x58F3E7",
                                      "x57190F", "x5A4AAB", "xFAD2A2", "x157479", "xD0C711", "xA46459", "xBD6B78", "xF475D7"]},
            "sami": [(4930, 260)],
        },
        "pops": {
            "finnish": ["sami"], "karelian": ["sami"], "norwegian": ["sami"],
        },
    },
    "STATE_EAST_KARELIA": {
        "sections": {
            # the Pomor White Sea coast (Kem, Soroka, Sumsky Posad), and the Onega shores: Petrozavodsk,
            # Kondopoga, Zaonezhye, Povenets and Pudozh
            "russian": {"provinces": ["x645723", "xD6546C", "x571684", "x3A0477", "xC16D56", "x21C080", "xE3121F",
                                      "xB0D6F8", "xE53818", "x51742F", "xB0726B"],
                        "anchors": [(4878, 475), (4878, 462), (4892, 439), (4915, 450), (4940, 470), (4900, 500)]},
            "karelian": [(4830, 380), (4820, 430), (4835, 490), (4845, 345), (4810, 470), (4862, 405), (4865, 440), (4855, 370)],   # Viena and Olonets Karelia
        },
        "pops": {
            "finnish": ["karelian"],
        },
    },
    "STATE_INGRIA": {    # Saint Petersburg
        "sections": {
            "finnish": {"provinces": ["xE9C671"], "anchors": [(4790, 530), (4800, 540), (4782, 525)]},                         # the Karelian Isthmus
            "estonian": [(4732, 575), (4735, 595), (4745, 565)],                        # by Narva
            "russian": [(4769, 547), (4782, 585), (4810, 560), (4850, 545), (4760, 600)],
        },
        "pops": {
            "east_german": ["estonian"],
        },
    },
    "STATE_OULU": {
        "sections": {
            "sami": [(4650, 200), (4700, 215), (4620, 225), (4740, 230)],              # Lapland: Enontekio, Inari, Utsjoki
            "finnish": [(4650, 300), (4700, 340), (4620, 380), (4740, 300), (4680, 400)],
        },
        "pops": {
            "swedish": ["finnish"],
        },
    },
    "STATE_UUSIMAA": {
        "sections": {
            # the Aboland archipelago and the Nyland coast: Ekenas, Helsingfors, Borga, Lovisa
            "swedish": {"provinces": ["xE041E0", "x33CFEC", "xD9DA78", "xE0C0E0", "x76CE44", "x0BA694", "xCC9AA7",
                                      "x07C636", "x85F5A0"]},
            "finnish": [(4604, 527), (4628, 483), (4589, 496), (4658, 513), (4690, 500)],
        },
    },
    "STATE_OSTROBOTHNIA": {
        "sections": {
            "swedish": [(4590, 420), (4600, 440), (4595, 455)],                        # the Swedish coast: Vaasa, Jakobstad
            "finnish": [(4640, 430), (4670, 450), (4650, 460), (4660, 415)],
        },
    },
    "STATE_WEST_KARELIA": {
        "sections": {
            "karelian": {"pocket": [(4825, 485, 3)]},                                 # Salmi and Suojarvi, by Lake Ladoga
            "finnish": [(4770, 490)],
        },
        "convert": {
            "russian": "karelian",
        },
    },

    # ---------------------------------------------------------------- Europe: Russia and Ukraine
    "STATE_KURSK": {
        "sections": {
            "ukrainian": [(4925, 858), (4960, 860), (5000, 865), (5030, 858), (4905, 845), (4925, 843)],  # Sloboda Ukraine
            "russian": [(4908, 809), (4987, 810), (5028, 823), (4955, 795), (4935, 822)],
        },
    },
    "STATE_CHERNIHIV": {
        "sections": {
            "russian": [(4823, 779), (4850, 775), (4865, 790)],                         # Starodub and the north
            "ukrainian": [(4808, 807), (4829, 825), (4858, 822), (4800, 830), (4840, 840)],
        },
        "pops": {
            "byelorussian": ["russian"],
        },
    },
    "STATE_ROSTOV": {
        "sections": {
            "ukrainian": [(4974, 936), (4985, 900), (4960, 915)],                       # Taganrog and the Azov coast
            "russian": [(5030, 900), (5050, 842), (5060, 870), (5060, 930), (5100, 900), (5003, 931)],
        },
    },

    # ---------------------------------------------------------------- Europe: the Carpathians and the Balkans
    "STATE_RUTHENIA": {
        "sections": {
            "hungarian": {"provinces": ["xA0531B"], "anchors": [(4615, 915)]},                                                 # the lowland south-west
            "ukrainian": [(4611, 898), (4640, 905), (4655, 915)],
        },
        "pops": {
            "south_german": ["hungarian"], "slovak": ["hungarian"], "polish": ["ukrainian"], "romanian": ["ukrainian"],
        },
    },
    "STATE_NORTHERN_TRANSYLVANIA": {
        "sections": {
                        "szekely": {"pocket": [(4670, 935, 1)], "anchors": [(4682, 975), (4690, 985), (4675, 965)]},  # with Nosnerland                                      # Csik and Udvarhely
            "romanian": [(4634, 943), (4628, 952), (4664, 950), (4650, 930)],
        },
        "pops": {
            "hungarian": ["szekely"],
            "south_german": {"szekely": 0.5, "romanian": 0.5}, "ashkenazi": {"szekely": 0.5, "romanian": 0.5},
        },
    },
    "STATE_SOUTHERN_TRANSYLVANIA": {
        "sections": {
                        "szekely": {"provinces": ["x51E0A0"], "pocket": [(4690, 988, 2), (4640, 978, 1)]},                                    # Haromszek
            "romanian": [(4635, 973), (4647, 980), (4620, 970), (4660, 975)],
        },
        "pops": {
            "hungarian": ["szekely"],
            "south_german": {"szekely": 0.5, "romanian": 0.5}, "ashkenazi": {"szekely": 0.5, "romanian": 0.5},
        },
    },
    "STATE_BESSARABIA": {
        "sections": {
            "ukrainian": {"provinces": ["x1E1DEF", "x5F2259", "x23621B", "xB0E0A0"]},
            "romanian": [(4754, 947)],
        },
        "pops": {
            "ukrainian": {"ukrainian": 0.75, "romanian": 0.25},
            "russian": {"ukrainian": 0.5, "romanian": 0.5},
            "bulgarian": ["ukrainian"], "turkish": ["ukrainian"],
            "ashkenazi": {"ukrainian": 0.2, "romanian": 0.8},
        },
    },
    "STATE_BANAT": {
        "sections": {
            "serb": {"provinces": ["xF56517", "x15C7D1", "x90E021", "xC381B6", "x1161A0"]},   # the western Banat plain
            "romanian": [(4600, 990)],                                               # Krasso-Szoreny, the east
        },
        "pops": {
            "hungarian": ["serb"], "south_german": ["serb"], "croat": ["serb"],
        },
    },
    "STATE_SLAVONIA": {
        "sections": {
            "serb": {"pocket": [(4542, 995, 2)]},                                       # eastern Slavonia and Srem
            "croat": [(4500, 990)],
        },
    },
    "STATE_BOSNIA": {
        "sections": {
            # roughly today's Republika Srpska: the Krajina, the Posavina corridor, the Drina and eastern Herzegovina
            "serb": {"provinces": ["xA40356", "xF06101", "x7C904A", "x3B7D2B", "xDA817B", "xD0A0A0", "x3F67BA",
                                   "x1121E0", "x9021E0"]},
            # Bihac, central Bosnia, Tuzla, Sarajevo and western Herzegovina
            "bosniak": {"provinces": ["x1E7362", "x50209F", "x19AF6A", "x23D67C", "xD021A0", "x51A0A0", "xAC2DD3",
                                      "x5F13FD"]},
        },
        "pops": {
            "croat": ["bosniak"], "sephardic": ["bosniak"],
        },
    },

    # ---------------------------------------------------------------- Europe: Anatolia and Thrace
    "STATE_EASTERN_THRACE": {
        "sections": {
            "greek": {"provinces": ["x2073F0", "x115006"]},                                    # Gallipoli and the Marmara shore
            "turkish": [(4735, 1105)],
        },
    },
    "STATE_AYDIN": {
        "sections": {
            "greek": [(4708, 1160), (4712, 1175), (4705, 1190), (4720, 1170)],         # Smyrna and the coast
            "turkish": [(4735, 1150), (4738, 1180), (4730, 1205), (4740, 1165)],
        },
        "pops": {
            "lacustrine_bantu": ["turkish"], "circassian": ["turkish"],
            "armenian": ["greek"], "sephardic": ["greek"], "north_italian": ["greek"], "bulgarian": ["greek"],
        },
    },
    "STATE_TRABZON": {
        "sections": {
            "greek": [(4993, 1116), (5021, 1116), (5040, 1125), (5005, 1130)],         # Trebizond and the Pontic east
            "turkish": [(4929, 1109), (4945, 1116), (4968, 1123), (4915, 1105)],
        },
        "pops": {
            "armenian": ["greek"], "georgian": ["greek"],
            "circassian": ["turkish"], "lacustrine_bantu": ["turkish"],
        },
    },
    "STATE_ERZURUM": {
        "sections": {
            "armenian": {"provinces": ["xD0901D"],
                         "anchors": [(5000, 1135), (5031, 1139), (5060, 1130), (5085, 1140)]},  # Erzincan, Erzurum, the north
            "kurdish": [(5010, 1165), (5040, 1170), (5080, 1180), (5100, 1165), (4996, 1164)],
        },
        "pops": {
            "turkish": ["kurdish"], "circassian": ["kurdish"], "lacustrine_bantu": ["kurdish"],
            "greek": ["armenian"], "georgian": ["armenian"], "sephardic": ["armenian"],
        },
    },
    "STATE_KARS": {
        "sections": {
            "georgian": [(5060, 1100), (5075, 1098), (5050, 1110)],                    # Ardahan and Artvin
            "armenian": [(5080, 1125), (5095, 1130), (5065, 1130)],                    # Kars
        },
        "pops": {
            "kurdish": ["armenian"], "azerbaijani": ["armenian"],
            "turkish": ["georgian"], "circassian": ["georgian"], "greek": ["georgian"],
        },
    },

    # ---------------------------------------------------------------- Europe: the west
    "STATE_ISTRIA": {
        "sections": {
            "slovene": {"provinces": ["x108021", "x56C78A"]},                         # Gorizia and Carniola
            "north_italian": {"provinces": ["x3060BF", "x36B2E3"]},                   # Trieste and the west coast
            "croat": {"provinces": ["xF0A040", "xB061C0"]},                           # inner and eastern Istria
        },
        "pops": {
            "south_german": ["north_italian"], "hungarian": ["croat"],
        },
    },
    "STATE_PROVENCE": {
        "sections": {
            "north_italian": {"provinces": ["x5080E0"]},                              # Nice (Sardinian in vanilla)
            "occitan": [(4240, 1035)],
        },
        "pops": {
            "sephardic": ["north_italian"], "french": ["occitan"],
        },
    },
    "STATE_LANGUEDOC": {
        "sections": {
            "catalan": {"pocket": [(4160, 1070, 1)]},                                 # Roussillon
            "occitan": [(4150, 1040)],
        },
    },
    "STATE_AQUITAINE": {
        "sections": {
            "basque": {"pocket": [(4065, 1060, 1)]},                                  # Labourd and Lower Navarre
            "occitan": [(4090, 1030)],
        },
    },
    "STATE_ARAGON": {
        "sections": {
            "aragonese": [(4065, 1070), (4086, 1078), (4100, 1075), (4105, 1092)],    # Huesca, the Pyrenees, the Franja
            "spanish": [(4075, 1095), (4075, 1120), (4060, 1105), (4090, 1115)],
        },
        "pops": {
            "catalan": ["aragonese"],
        },
    },
    "STATE_LEON": {
        "sections": {
            "asturleonese": [(3955, 1075), (3965, 1085), (3950, 1095)],
            "spanish": [(3960, 1110), (3970, 1120), (3945, 1115)],
        },
        "pops": {
            "galician": ["asturleonese"],
        },
    },

    # Western Europe region, reviewed against 1836
    "STATE_WALES": {
        "sections": {
            # "Little England beyond Wales" in south Pembrokeshire, and anglicised Cardiff and Monmouthshire
            "british": {"provinces": ["xA0A040", "x2020C0"]},
            "welsh": [(4004, 795), (4002, 766), (4017, 780)],
        },
    },
    "STATE_BRITTANY": {
        "sections": {
            # Basse-Bretagne, west of the Saint-Brieuc to Vannes line, spoke Breton
            "breton": {"provinces": ["x32C2E2", "xD0E080", "xD584A0", "x2368E7", "x2BD902", "x55607E"]},
            "french": [(4050, 942), (4052, 918), (4056, 903)],                        # Gallo Haute-Bretagne: Rennes, Nantes
        },
    },
    "STATE_ALSACE_LORRAINE": {
        "sections": {
            # the map puts the Metz hub province on the Saar border, covering Thionville and Forbach:
            # German Lorraine, Moselle and Rhine Franconian like the Saar; the south (Chateau-Salins) is French
            "north_german": {"provinces": ["x4899A2"]},
            "french": {"provinces": ["xF0C0A0"]},
            "alemannic": [(4267, 898), (4261, 923)],                                  # Alsace
        },
        "convert": {"south_german": "north_german"},
    },
    "STATE_RHINELAND": {
        "sections": {
            "south_german": {"owners": ["BAV"]},                                      # the Bavarian Palatinate
            "north_german": [(4254, 878), (4250, 866)],                               # Prussian Saarbrucken and Trier
        },
    },
    "STATE_WALLONIA": {
        "sections": {
            "north_german": {"owners": ["LUX"]},                                      # Luxembourgish-speaking Luxembourg
            "wallonian": [(4211, 854), (4222, 843), (4202, 851)],
        },
    },
    "STATE_FRENCH_LOW_COUNTRIES": {
        "sections": {
            "flemish": {"provinces": ["xD0854D"]},                                    # the Westhoek by Dunkirk, Flemish-speaking
            "french": [(4144, 841), (4167, 844), (4157, 852)],
        },
    },
    "STATE_LOWLANDS": {
        "sections": {
            "scottish_gaelic": {"provinces": ["x206080"]},                            # Highland Perthshire, Gaelic-speaking
            "scottish": [(4020, 682), (3994, 681), (4042, 632)],
        },
    },

    # Southern Europe region, reviewed against 1836
    "STATE_BASQUE_COUNTRY": {
        "sections": {
            "spanish": {"provinces": ["x9EC9B8"]},                                    # the Ribera of Navarre, Tudela
            "basque": [(4050, 1065), (4039, 1061), (4028, 1054), (4063, 1067)],
        },
    },
    "STATE_VALENCIA": {
        "sections": {
            "spanish": {"provinces": ["x99E5CE"]},                                    # the Castilian-speaking interior: Requena, Utiel
            "catalan": [(4081, 1154), (4092, 1138), (4084, 1170)],
        },
    },
    "STATE_UPPER_ANDALUSIA": {
        "sections": {
            "british": {"provinces": ["xBC6ED3"]},                                       # Gibraltar
            "spanish": [(4019, 1218), (4010, 1200), (4034, 1215)],
        },
        "pops": {
            "sephardic": ["british"], "north_italian": ["british"], "maltese": ["british"], "portuguese": ["british"],
        },
    },
    "STATE_RHONE": {
        "sections": {
            "occitan": {"provinces": ["x704060", "xB8E48D", "x73F176"]},              # Valence and the Drome, Occitan-speaking
            "francoprovencal": [(4209, 987), (4194, 989), (4229, 1003)],              # Lyon, Saint-Etienne, Grenoble
        },
    },
    "STATE_SAVOY": {
        "sections": {
            "francoprovencal": [(4232, 989)],
        },
        "convert": {"north_italian": "francoprovencal"},   # vanilla's Savoy Italians; Savoyards spoke Franco-Provencal
    },
    "STATE_PIEDMONT": {
        "sections": {
            "francoprovencal": {"provinces": ["x90C060"]},                            # the Aosta valley
            "north_italian": [(4274, 1006), (4308, 1021), (4286, 993)],
        },
        "convert": {"french": "francoprovencal"},          # Aosta's French-writing, Franco-Provencal-speaking people
    },

    # Central Europe region, reviewed against 1836
    "STATE_SCHLESWIG_HOLSTEIN": {
        "sections": {
            "danish": {"provinces": ["x78B203", "xE3C876"]},                          # Danish-speaking North Schleswig
            "north_german": [(4329, 730), (4302, 715), (4338, 739)],
        },
    },
    # Lusatia: the Sorbs of Cottbus (Lower Lusatia), Hoyerswerda and Bautzen (Upper Lusatia)
    "STATE_SAXONY": {
        "sections": {
            "sorb": {"provinces": ["x43CE26"]},
            "north_german": [(4422, 827), (4381, 825), (4343, 839)],
        },
    },
    "STATE_LOWER_SILESIA": {
        "sections": {
            "sorb": {"provinces": ["x614121"]},
            "north_german": [(4487, 827), (4443, 825), (4469, 823)],
        },
    },
    "STATE_BRANDENBURG": {
        "sections": {
            "sorb": {"provinces": ["xDF4020"]},
            "north_german": [(4406, 779), (4396, 792), (4454, 768)],
        },
        "convert": {"north_german": {"sorb": 0.03}},   # vanilla has no Lower Lusatian Sorbs
    },
    "STATE_UPPER_SILESIA": {
        "sections": {
            "north_german": {"provinces": ["x88194B"]},                               # Neisse, German-speaking
            "polish": [(4509, 839), (4506, 852), (4522, 843)],
        },
    },
    "STATE_MORAVIA": {
        "sections": {
            # Austrian Silesia and the Moravian Sudetes (Troppau, Jagerndorf, Freiwaldau), Silesian German
            "north_german": {"provinces": ["x4B3444", "xF0E080"]},
            "polish": {"provinces": ["x71E080"]},                                     # Teschen
            "south_german": {"provinces": ["x12778D"]},                               # Znaim and Iglau, joining the Bohemian rim
            "czech": [(4471, 883), (4492, 870), (4484, 885)],
        },
    },
    "STATE_STYRIA": {
        "sections": {
            "slovene": {"provinces": ["xB4D292"]},                                    # southern Carinthia, Slovene-speaking
            "south_german": [(4443, 948), (4414, 934), (4455, 944)],
        },
    },
    "STATE_TYROL": {
        "sections": {
            "alemannic": {"provinces": ["xD0C0E0"]},                                  # Vorarlberg
            "south_german": [(4348, 943), (4381, 950), (4397, 928)],
        },
    },
    "STATE_BADEN": {
        "sections": {
            "alemannic": {"provinces": ["xB08061", "xAEBA2A"]},                       # the Breisgau, the Black Forest and Lake Constance
            "south_german": [(4290, 888), (4304, 877)],
        },
        "convert": {"south_german": {"alemannic": 0.3}},   # southern Baden spoke Alemannic
    },

    # Eastern Europe region, reviewed against 1836
    "STATE_WEST_PRUSSIA": {
        "sections": {
            # Pomerelia: Kashubia, Putzig, Konitz, the Kulm land and Strasburg, Polish-speaking countryside
            "polish": {"provinces": ["x178C99", "x611F2F", "x945000", "x41A021", "x55FD02", "x374AC3"]},
            "north_german": [(4520, 737), (4526, 731), (4519, 748)],                  # Danzig, Elbing, Marienburg
        },
    },
    "STATE_EAST_PRUSSIA": {
        "sections": {
            "lithuanian": {"provinces": ["x72FDF3", "x40A0A0", "x981EBE", "x2399A2"]},   # Lithuania Minor: Memel, Tilsit
            # Masuria and southern Warmia: Polish-speaking Masurians and Warmians
            "polish": {"provinces": ["x9FD037", "xBF9F20", "x47C900", "x7D6DC3", "xAEA6D6", "xC04521", "xEEF586"]},
            "north_german": [(4554, 719), (4565, 718), (4558, 735)],                  # Konigsberg and Natangen
        },
        "convert": {"north_german": {"polish": 0.3}},   # vanilla undercounts the Masurians
    },
    "STATE_POSEN": {
        "sections": {
            # the German west and north: Meseritz, Neutomischel, Fraustadt and Lissa, Deutsch Krone, the Netze and Bromberg
            "north_german": {"provinces": ["xC32D8B", "xE513C0", "x2141A0", "x085962", "xFCC7B7"]},
            "polish": [(4483, 796), (4495, 791), (4503, 821)],
        },
    },
    "STATE_LESSER_POLAND": {
        "sections": {
            "ukrainian": {"provinces": ["xEB0783", "x44ACBB"]},                       # the Chelm land and Hrubieszow
            "polish": [(4602, 826), (4600, 792), (4612, 808)],
        },
    },
    "STATE_MAZOVIA": {
        "sections": {
            "byelorussian": {"provinces": ["xDE551D", "x4969E4", "xC06121"]},         # Bielsk, Sokolka and Podlasie
            "polish": [(4535, 777), (4604, 764), (4567, 779)],
        },
        "pops": {
            "ukrainian": ["byelorussian"],
        },
    },
    "STATE_WEST_GALICIA": {
        "sections": {
            "ukrainian": {"provinces": ["x90E060", "xC7B7B8"]},                       # the Lemkos and Sanok
            "polish": [(4540, 862), (4588, 854), (4605, 855)],
        },
    },
    "STATE_EAST_GALICIA": {
        "sections": {
            "polish": {"provinces": ["xA2805F", "xCAE5B0", "x11A021"]},               # west of the San, and Lwow
            "ukrainian": [(4651, 889), (4666, 908), (4673, 870), (4635, 884)],
        },
    },
    "STATE_BREST": {
        "sections": {
            "ukrainian": {"provinces": ["xAB3AC5", "xBFDF20", "x157352", "xCCD197", "x862F77"]},   # West Polesia: Brest, Kobryn, Pinsk
            "byelorussian": [(4645, 748), (4676, 761), (4695, 735), (4709, 789)],
        },
    },
    "STATE_VILNIUS": {
        "sections": {
            "byelorussian": {"provinces": ["x41E061"]},                               # the Belarusian-speaking south, towards Lida
            "lithuanian": [(4684, 705), (4669, 725)],
        },
    },
    "STATE_CHERSON": {
        "sections": {
            "romanian": {"provinces": ["x3E66A1", "xA81C77"]},                        # the Moldovans of the left bank: Dubossary, Tiraspol
            "russian": {"provinces": ["x716121", "x89CE7C", "xB02161"]},              # Odessa, Nikolaev and Kherson
            "ukrainian": [(4805, 927), (4858, 918), (4888, 913), (4782, 907)],
        },
    },

    # Balkans region, reviewed against 1836
    "STATE_CROATIA": {
        "sections": {
            "serb": {"provinces": ["xB339EC", "x71A0C0", "x70DF00"]},                # the Military Frontier: Lika, Otocac, Kordun and Banija
            "croat": [(4459, 980), (4442, 996), (4476, 992)],
        },
    },
    "STATE_DALMATIA": {
        "sections": {
            "serb": {"provinces": ["xEFA0C0"]},                                       # Knin and the Dalmatian Zagora
            "croat": [(4474, 1044), (4492, 1061)],
        },
    },
    "STATE_ALBANIA": {
        "sections": {
            "greek": {"provinces": ["x7BE071"]},                                      # Northern Epirus: Gjirokaster, Delvine
            "albanian": [(4555, 1109), (4543, 1105), (4553, 1080)],
        },
    },
    "STATE_SKOPIA": {
        "sections": {
            "albanian": {"provinces": ["x596DE2", "x800FE7"]},                        # Tetovo, Gostivar, Debar
            "bulgarian": [(4594, 1084), (4606, 1095), (4593, 1100)],
        },
    },
    "STATE_KOSOVO": {
        "sections": {
            "serb": {"provinces": ["xB852BB"]},                                       # the north, towards the Ibar
            "albanian": [(4583, 1075), (4566, 1076), (4575, 1065)],
        },
    },
    "STATE_EASTERN_SERBIA": {
        "sections": {
            "romanian": {"provinces": ["x40AF95"]},                                   # the Timok Vlachs, Negotin
            "albanian": {"provinces": ["xD021E0"]},                                   # Toplica, Albanian until 1878
            "serb": [(4598, 1051), (4589, 1037), (4602, 1035)],
        },
    },
    "STATE_BULGARIA": {
        "sections": {
            "turkish": {"provinces": ["xB55757", "x2038F6", "xEC96F3", "x64275F"]},   # the Deliorman, Razgrad and Shumen
            "bulgarian": [(4620, 1065), (4656, 1051), (4669, 1060)],
        },
    },
    "STATE_NORTHERN_THRACE": {
        "sections": {
            "turkish": {"provinces": ["xC7D441", "xF021A0", "x0DE556"]},              # Kardzhali, Haskovo, towards Edirne
            "bulgarian": [(4654, 1076), (4640, 1079), (4689, 1081), (4720, 1081)],
        },
    },
    "STATE_WESTERN_THRACE": {
        "sections": {
            "turkish": {"provinces": ["xBE51B7", "x6181D2", "x0261AB"]},              # Komotini, Xanthi, Soufli: a Muslim majority
            "greek": [(4646, 1110), (4629, 1107), (4687, 1112)],
        },
        "pops": {
            "bulgarian": ["greek"],
        },
    },
    "STATE_THESSALIA": {
        "sections": {
            "albanian": {"provinces": ["x18C9AD"]},                                   # Chameria, the Cham Albanians
            "greek": [(4588, 1150), (4605, 1153), (4564, 1155)],
        },
    },
    "STATE_SLOVAKIA": {
        "sections": {
            # the Hungarian south: Csallokoz, Komarom, Hont and Gomor
            "hungarian": {"provinces": ["x516161", "xD06161", "xB386BA", "x20C000"]},
            "slovak": [(4517, 886), (4537, 899), (4581, 898), (4491, 901)],
        },
    },
    "STATE_BEKES": {
        "sections": {
            "hungarian": {"provinces": ["xEAAEFA", "x134D95"]},                       # the Bekes and Bihar plain, Szatmar
            "romanian": [(4600, 960), (4618, 942), (4586, 962)],
        },
    },

    # Russia region, reviewed against 1836
    "STATE_TVER": {
        "sections": {
            "karelian": {"pocket": [(4935, 612, 2)]},                                 # the Tver Karelians of Vesyegonsk and Bezhetsk
            "russian": [(4918, 645), (4875, 667), (4860, 645)],
        },
    },
    # the Volga-Ural peoples: Mordvins, Mari, Udmurts, Bashkirs, Komi
    "STATE_TAMBOV": {
        "sections": {
            "mordvin": {"pocket": [(5115, 735, 5)]},                                  # Saransk, Insar, Krasnoslobodsk, Temnikov
            "russian": [(5046, 780), (4996, 794), (5118, 764)],
        },
    },
    "STATE_NIZHNY_NOVGOROD": {
        "sections": {
            "mordvin": {"pocket": [(5115, 705, 2)]},                                  # Lukoyanov and Ardatov
            "russian": [(5090, 657), (5081, 692), (5099, 645)],
        },
    },
    "STATE_CHUVASHIA": {
        "sections": {
            "mari": {"pocket": [(5170, 645, 3)]},                                     # the Mari north of the Volga
            "chuvash": [(5185, 663), (5172, 705), (5163, 689)],
        },
    },
    "STATE_VYATKA": {
        "sections": {
            "mari": {"pocket": [(5205, 640, 2)]},                                     # Yaransk and Urzhum
            "udmurt": {"pocket": [(5285, 630, 10)]},                                  # Glazov, Sarapul, Izhevsk, Malmyzh
            "russian": [(5242, 567), (5206, 600), (5280, 560), (5241, 610)],
        },
    },
    "STATE_UFA": {
        "sections": {
            "russian": {"pocket": [(5370, 706, 2)]},                                  # Ufa
            "bashkir": [(5400, 700), (5410, 740), (5390, 780), (5362, 749), (5420, 670)],   # the Urals and the south
            "tatar": [(5330, 690), (5340, 720), (5325, 745)],                         # Birsk and the west
        },
    },
    "STATE_PERM": {
        "sections": {
            "ugrian": [(5340, 480), (5400, 470), (5380, 500)],                        # the Komi-Permyaks and the Mansi
            "bashkir": {"pocket": [(5400, 655, 3)]},                                  # Krasnoufimsk and Osa, joining Ufa's
            "russian": [(5346, 598), (5354, 614), (5392, 640), (5333, 560)],
        },
    },
    "STATE_VOLOGDA": {
        "sections": {
            "ugrian": [(5235, 495), (5300, 450), (5380, 420), (5250, 420), (5420, 380)],   # the Komi-Zyrians: Ust-Sysolsk, Yarensk
            "russian": [(5016, 570), (5062, 539), (5146, 525), (5180, 560)],
        },
    },
    # the North Caucasus: vanilla's 1836 nations (Circassia CIR, Chechnya CHC)
    "STATE_KUBAN": {
        "sections": {
            "ukrainian": {"owners": ["RUS"]},                                         # the Black Sea Cossacks north of the Kuban
            "circassian": {"owners": ["CIR"]},
        },
        "pops": {
            "russian": ["ukrainian"], "greek": ["ukrainian"], "east_german": ["ukrainian"],
            "abkhazian": ["circassian"], "caucasian_turk": ["circassian"],
        },
    },
    "STATE_NORTH_CAUCASUS": {
        "sections": {
            "circassian": {"owners": ["CIR"], "provinces": ["xEE9B40", "x405080"]},   # Kabarda, Nalchik
            "ossetian": {"provinces": ["x0BDBDA", "x41D080", "x205781"]},             # Vladikavkaz and Ossetia
            "chechen": [(5142, 1042), (5139, 1052), (5127, 1040)],                    # Chechnya and Ingushetia, the Terek line
        },
        "pops": {
            "caucasian_turk": ["circassian"], "kazak": ["chechen"],
        },
    },

    # Siberia region, reviewed against 1836: Russians along the Siberian road and the southern river
    # valleys; the native peoples held the taiga, the tundra and the steppe edges
    "STATE_URAL": {
        "sections": {
            "ugrian": [(5480, 510), (5540, 520), (5500, 530)],                        # the Mansi north of Verkhoturye
            "bashkir": {"pocket": [(5442, 680, 3)]},                                  # the Ekaterinburg Bashkirs, joining Ufa's
            "russian": [(5475, 642), (5460, 615), (5551, 676), (5475, 584)],
        },
    },
    "STATE_CHELYABINSK": {
        "sections": {
            "kazak": {"owners": ["KZH", "OZH"]},                                      # the Junior and Middle Juz
            "bashkir": [(5420, 740), (5441, 748), (5420, 720)],                       # the Trans-Ural Bashkir steppe
            "russian": [(5490, 704), (5441, 706), (5434, 828), (5480, 740)],          # Chelyabinsk, Zlatoust, the Orenburg line
        },
    },
    "STATE_TOBOLSK": {
        "sections": {
            "ugrian": [(5620, 570), (5700, 570), (5780, 570), (5650, 590)],          # the Konda and Tavda taiga: Mansi and Khanty
            # the Siberian Tatar villages of the Irtysh: Tobolsk and Tara
            "tatar": {"pocket": [(5668, 675, 4), (5740, 665, 3)], "anchors": [(5800, 675), (5835, 685)]},   # Tara to Baraba
            "russian": [(5756, 690), (5774, 708), (5583, 690), (5700, 720), (5700, 640), (5810, 720)],
        },
        "add_pops": {"ugrian": 4000},
        "convert": {"russian": {"tatar": 0.03}},     # vanilla undercounts the Siberian Tatars
    },
    "STATE_TOMSK": {
        "sections": {
            "ugrian": [(5900, 560), (6000, 570), (6080, 580), (5850, 580)],           # Narym: the Selkups and Khanty
            # the Baraba Tatars of the Baraba steppe, and the Shors and Teleuts of the Kuznetsk Alatau
            "tatar": {"pocket": [(5900, 690, 6), (6090, 765, 6)], "anchors": [(5855, 672), (5845, 655)]},
            "kazak": {"pocket": [(5840, 812, 3)]},                                    # the Kulunda steppe
            "russian": [(5982, 703), (6004, 752), (6020, 658), (6085, 716), (5900, 700)],
        },
        "add_pops": {"ugrian": 6000},                                                  # vanilla has no Narym Selkups or Khanty
    },
    "STATE_KRASNOYARSK": {
        "sections": {
            "tatar": {"pocket": [(6225, 740, 10)], "provinces": ["x06EE0F"]},                                 # the Khakas of the Minusinsk basin
            "russian": [(6270, 645), (6165, 644), (6312, 647)],
        },
    },
    "STATE_UPPER_YENISEYSK": {
        "sections": {
            "russian": {"pocket": [(6248, 538, 4)]},                                  # Yeniseisk
            "ugrian": [(6200, 80), (6400, 100), (6050, 100), (6300, 180)],            # Taymyr: the Nganasan, Enets and Nenets
            "evenki": [(6248, 400), (6400, 450), (6100, 400), (6500, 300), (6000, 550)],
        },
        "convert": {"evenki": {"ugrian": 0.15}},
    },
    "STATE_IRKUTSK": {
        "sections": {
            "buryat": {"pocket": [(6530, 755, 8)]},                                   # Ust-Orda and the Kuda steppe
            "russian": [(6486, 780), (6405, 705), (6369, 689), (6562, 600)],          # the Siberian road and the upper Lena
            "evenki": [(6400, 500), (6550, 480), (6700, 500), (6680, 650), (6760, 700)],   # the taiga: the Lower Tunguska, Vitim
        },
        "add_pops": {"evenki": 6000},
    },
    "STATE_BURYATIA": {
        "sections": {
            "russian": {"pocket": [(6547, 811, 2), (6526, 828, 1)]},                  # Verkhneudinsk and Kyakhta
            "buryat": [(6443, 810), (6608, 753), (6500, 760)],
        },
    },
    "STATE_TRANS_BAIKAL": {
        "sections": {
            "buryat": {"pocket": [(6679, 840, 6)]},                                   # the Aga steppe
            "russian": [(6690, 798), (6742, 809), (6800, 825)],                       # Chita and the Nerchinsk mines
            "evenki": [(6650, 650), (6800, 650), (6925, 691), (6900, 760), (6620, 700)],   # the taiga and the upper Amur
        },
    },
    "STATE_YAKUTSK": {
        "sections": {
            "russian": {"pocket": [(7035, 466, 2)]},                                  # Yakutsk
            "evenki": [(6600, 400), (6600, 200), (6700, 600), (6945, 614), (7100, 640)],   # the Vilyuy, Olenyok, Aldan and Okhotsk taiga
            "yakut": [(6869, 404), (6861, 510), (6900, 300), (7050, 200), (7000, 420)],
        },
        "convert": {"yakut": {"evenki": 0.1}},
    },
    "STATE_KOLYMA": {
        "sections": {
            "chukchi": [(7700, 200), (7750, 350), (7650, 100)],                      # Chukotka, independent in 1836
            "evenki": [(7266, 481), (7400, 500), (7550, 520)],                       # the Evens of the Okhotsk mountains
            "yakut": [(7382, 282), (7381, 344), (7598, 270), (7250, 200)],
        },
        "convert": {"yakut": {"chukchi": 0.15, "evenki": 0.15}},
    },

    # Northeast Asia region, reviewed against 1836
    "STATE_HOKKAIDO": {
        "sections": {
            "japanese": {"owners": ["JAP"]},                                          # the Matsumae domain in the south-west
            "ainu": [(7318, 1062), (7335, 1035), (7387, 1051)],                       # Ezochi
        },
    },
    "STATE_SAKHALIN": {
        "sections": {
            "ainu": {"owners": ["AIN", "EZO", "ALK"]},                                # southern Sakhalin and the Kurils
            "evenki": {"owners": ["SKH", "ULT"]},                                     # the Nivkh and Uilta of the north
        },
        "pops": {
            "inuit": ["ainu"], "japanese": ["ainu"], "russian": ["evenki"],
        },
    },
    "STATE_KAMCHATKA": {
        "sections": {
            # Petropavlovsk, and the Kamchatka valley forts: Nizhnekamchatsk and Ust-Kamchatsk
            "russian": {"pocket": [(7711, 765, 2), (7785, 658, 2)]},
            "inuit": {"pocket": [(110, 360, 4)]},                                     # the Yupik of the Chukotka coast
            "chukchi": [(7853, 448), (7717, 719), (8100, 300), (7900, 600)],         # Chukchi, Koryaks and Itelmens
        },
    },
    "STATE_OKHOTSK": {
        "sections": {
            "russian": {"pocket": [(7350, 556, 2)]},                                  # Okhotsk
            "evenki": [(7531, 553), (7171, 707), (7649, 435)],
        },
    },
    "STATE_SHENGJING": {
        "sections": {
            "manchu": [(6930, 1100), (6925, 1080), (6935, 1130)],                     # the eastern hills: Xingjing, Fenghuang
            "han": [(6870, 1096), (6869, 1165), (6886, 1124), (6898, 1093), (6850, 1080)],   # the Liao plain and Liaodong
        },
    },
    "STATE_NORTHERN_MANCHURIA": {
        "sections": {
            "mongol": [(6750, 900), (6770, 850), (6760, 960)],                       # the Barga Mongols of Hulunbuir
            "evenki": [(6850, 800), (6950, 790), (6800, 800)],                       # the Orochen, Evenk and Daur of the Khingan
            "manchu": [(6914, 944), (6975, 975), (6960, 911), (7030, 900)],
        },
    },
    "STATE_SOUTHERN_MANCHURIA": {
        "sections": {
            "mongol": {"pocket": [(6920, 985, 2)]},                                   # the Khorchin banners
            "han": [(6923, 1052), (6940, 1090), (6930, 1030)],                       # Han settlers on the south-west plain, Changchun
            "manchu": [(6981, 1049), (7026, 991), (7100, 1000), (7050, 1060)],
        },
        "convert": {"korean": "manchu"},   # Korean settlement north of the Tumen began only in the 1860s
    },

    # North China region, reviewed against 1836 (vanilla has no Hui culture, so the Hui stay Han)
    "STATE_GANSU": {
        "sections": {
            "tibetan": [(6411, 1230), (6380, 1250), (6440, 1245)],                    # Amdo: the Xining country
            "han": [(6346, 1155), (6382, 1170), (6247, 1140), (6300, 1150)],          # the Hexi corridor
        },
        # vanilla's 1.7M Gansu "Mongols" stand for the Tibetans and Han of Amdo and the corridor;
        # the Kazakhs came only in the 20th century
        "convert": {"mongol": {"tibetan": 0.5, "han": 0.5}, "kazak": "han"},
    },
    "STATE_NINGXIA": {
        "sections": {
            "tibetan": {"pocket": [(6430, 1300, 4)]},                                 # Labrang and the Gannan grasslands
            "han": [(6465, 1244), (6510, 1274), (6437, 1263), (6475, 1306)],
        },
        "add_pops": {"tibetan": 120000},                                               # vanilla has none here
    },
    "STATE_XIAN": {
        "sections": {
            "mongol": {"pocket": [(6560, 1185, 3)]},                                  # the southern Ordos banners
            "han": [(6579, 1291), (6533, 1320), (6544, 1292), (6592, 1230)],
        },
        "convert": {"mongol": {"han": 0.9}},       # northern Shaanxi was Han; the Ordos Mongols were few
    },
    "STATE_HINGGAN": {
        "sections": {
            # Han farmers along the Great Wall by 1836: the Tumed plain at Guihua, south Chahar, and Rehe
            "han": [(6640, 1135), (6690, 1105), (6760, 1075), (6800, 1040), (6720, 1090)],
            "mongol": [(6541, 1123), (6599, 1155), (6700, 1000), (6850, 980), (6620, 1080)],
        },
    },
    "STATE_ULIASTAI": {
        "sections": {
            "mongol": [(6389, 974)],
        },
        "convert": {"kazak": "mongol"},            # Kazakhs reached Kobdo only from the 1860s
    },

    # Central Asia region, reviewed against 1836: vanilla's 1836 khanates and hordes are the record
    # (Khiva KHI, Bukhara BUK, Kokand KOK, the Kazakh Juzes KZH/OZH/UZH, the Bukey Horde BKH, Turkmen TRM)
    "STATE_UZBEKIA": {
        "sections": {
            "kazak": [(5560, 1070), (5600, 1058), (5530, 1080)],                      # the Kyzylkum
            "turkmen": [(5520, 1180), (5540, 1195)],                                  # the Ersari of the Amu Darya
            "tajik": {"pocket": [(5650, 1170, 4)]},                                   # the hills of Urgut and Panjakent
            "uzbek": [(5625, 1152), (5565, 1156), (5595, 1127), (5587, 1171)],
        },
    },
    "STATE_KHIVA": {
        "sections": {
            "kazak": {"owners": ["KZH"]},                                             # the Aral shore (with the Karakalpaks)
            "turkmen": {"owners": ["TRM"]},                                           # the Yomut
            "uzbek": {"owners": ["KHI"]},
        },
    },
    "STATE_FERGANA": {
        "sections": {
            "kirgiz": {"provinces": ["x4B7066", "xB24B12", "xFB192C", "x1C545C"]},    # the mountain rim
            "tajik": {"provinces": ["x542EFD", "xC78F24"]},                           # Khujand and Isfara
            "uzbek": [(5674, 1110), (5715, 1124), (5731, 1125)],                      # Tashkent, Kokand, Andijan
        },
    },
    "STATE_KIRGHIZIA": {
        "sections": {
            "uzbek": {"pocket": [(5755, 1130, 4)]},                                   # Osh, Uzgen and Jalal-Abad
            "kirgiz": [(5790, 1066), (5737, 1079), (5872, 1080), (5850, 1110)],
        },
    },
    "STATE_TAJIKISTAN": {
        "sections": {
            "uzbek": {"pocket": [(5664, 1203, 3)]},                                   # the Lakai and Kungrad of Kurgan-Tube
            "tajik": [(5661, 1172), (5713, 1158), (5729, 1214)],
        },
    },
    "STATE_SYRDARYA": {
        "sections": {
            "uzbek": {"pocket": [(5648, 1051, 2), (5678, 1082, 2)]},                  # Turkestan and Chimkent
            "kazak": [(5592, 1005), (5510, 992), (5700, 1020), (5650, 950)],
        },
    },
    "STATE_URALSK": {
        "sections": {
            "russian": {"owners": ["RUS"]},                                           # the Ural Cossacks: Uralsk, Guryev
            "turkmen": {"owners": ["TRM"]},                                           # Mangyshlak
            "kazak": [(5324, 945), (5200, 900), (5350, 880)],                         # the Junior Juz and the Bukey Horde
        },
        "pops": {
            "tatar": ["russian"],
        },
    },
    "STATE_SEMIRECHE": {
        "sections": {
            "russian": {"owners": ["RUS"]},                                           # the Irtysh line: Semipalatinsk, Ust-Kamenogorsk
            "kazak": [(5813, 870), (5850, 920), (5800, 800)],
        },
        "pops": {
            "tatar": ["russian"],
        },
    },
    "STATE_AKMOLINSK": {
        "sections": {
            "russian": {"owners": ["RUS"]},                                           # the Ishim line, Petropavlovsk
            "kazak": [(5600, 850), (5650, 800)],
        },
        "pops": {
            "tatar": ["russian"], "mordvin": ["russian"],
        },
    },
    "STATE_DZUNGARIA": {
        "sections": {
            "manchu": {"pocket": [(5938, 1035, 2)]},                                  # the Ili garrison: Manchu, Sibe, Solon
            "uighur": [(5950, 1050), (5960, 1020)],                                   # the Taranchi of the Ili valley
            "mongol": [(6000, 940), (6060, 960), (5970, 990), (6150, 930)],          # Torghuts and Olots: Tarbagatai, Khobuksar
            "han": [(6091, 1036), (6150, 1050), (6230, 1060), (6200, 1100)],         # Urumqi and Barkol
        },
        "pops": {
            "kazak": ["mongol"],
        },
    },
    "STATE_TIANSHAN": {
        "sections": {
            "kirgiz": {"provinces": ["x6F4ACC", "xE6D691", "x5314CE"]},              # Ulugqat, Artux and the western mountains
            "tajik": {"provinces": ["x0D13D1", "x2EAC48"]},                           # the Sarikol Tajiks at Tashkurgan
            "uighur": [(5931, 1110), (5909, 1215), (5860, 1170), (6000, 1150)],
        },
    },
    "STATE_JETISY": {
        "sections": {
            "kirgiz": [(5826, 1050), (5900, 1050), (5860, 1055)],                    # the Tian Shan
            "kazak": [(5830, 900), (5917, 931), (5850, 980), (6000, 900)],           # the Senior Juz
        },
    },

    # Greater Persia region, reviewed against 1836 (vanilla's 1836 khanates and chiefdoms are the record)
    "STATE_GREATER_CAUCASUS": {
        "sections": {
            "abkhazian": {"owners": ["ABK"]},                                         # the Abkhaz principality
            "ossetian": {"pocket": [(5090, 1072, 2)]},                                # South Ossetia
            "armenian": {"pocket": [(5112, 1097, 1), (5080, 1104, 1)]},              # Tiflis, and Javakheti (settled 1829-30)
            "azerbaijani": {"pocket": [(5140, 1095, 2)], "provinces": ["x9BC69B"]},   # Borchali
            "georgian": [(5060, 1086), (5097, 1097), (5125, 1079), (5070, 1070)],
        },
    },
    "STATE_ARMENIA": {
        "sections": {
            "azerbaijani": {"pocket": [(5131, 1159, 2)]},                             # Nakhchivan and Sharur
            "armenian": [(5124, 1138), (5095, 1120)],
        },
    },
    "STATE_AZERBAIJAN": {
        "sections": {
            "dagestani": {"pocket": [(5202, 1098, 2)]},                               # the Lezgins of Quba
            "persian": {"pocket": [(5235, 1129, 1)]},                                 # the Tats of Apsheron
            "azerbaijani": [(5199, 1129), (5221, 1127), (5210, 1160)],
        },
    },
    "STATE_ELIZAVETPOL": {
        "sections": {
            "armenian": {"pocket": [(5151, 1140, 4)]},                                # Mountainous Karabakh
            "azerbaijani": [(5158, 1122), (5167, 1110), (5134, 1110)],
        },
    },
    "STATE_URMIA": {
        "sections": {
            "assyrian": {"pocket": [(5120, 1204, 2)]},                                # the Urmia plain
            "azerbaijani": [(5122, 1169), (5108, 1168), (5113, 1185)],                # Khoy, Maku, Salmas
            "kurdish": [(5115, 1225), (5120, 1238)],                                  # the Mukri country south of the lake
        },
    },
    "STATE_IRAKAJEMI": {
        "sections": {
            "azerbaijani": {"pocket": [(5205, 1245, 2)], "provinces": ["x68FFB7"]},   # Khamseh, Zanjan
            "persian": [(5273, 1262), (5252, 1288), (5190, 1276)],
        },
    },
    "STATE_ISFAHAN": {
        "sections": {
            "luri": {"pocket": [(5250, 1335, 3)]},                                    # the Bakhtiari of Chaharmahal
            "persian": [(5278, 1335), (5331, 1351), (5310, 1337)],
        },
    },
    "STATE_FARS": {
        "sections": {
            "luri": {"pocket": [(5240, 1375, 2)]},                                    # the Mamasani and Kohgiluyeh Lurs
            "persian": [(5280, 1398), (5255, 1422), (5309, 1425)],
        },
    },
    "STATE_LARISTAN": {
        "sections": {
            "bedouin": {"owners": ["OMA", "BHN"]},                                    # the Arab coast, Oman's Bandar Abbas lease
            "persian": [(5364, 1429), (5300, 1440)],
        },
    },
    "STATE_KERMAN": {
        "sections": {
            "baluchi": {"pocket": [(5450, 1420, 2)]},                                 # Narmashir and the east
            "persian": [(5431, 1397), (5380, 1380)],
        },
    },
    "STATE_SISTAN": {
        "sections": {
            "persian": {"owners": ["KAN"]},                                           # the Sistan oasis, Persian-speaking
            "baluchi": [(5482, 1470), (5481, 1410), (5479, 1502)],
        },
    },
    "STATE_KHORASAN": {
        "sections": {
            "kurdish": {"pocket": [(5415, 1205, 4)]},                                 # the Kurds of Quchan and Bojnurd
            "persian": [(5460, 1245), (5415, 1244), (5436, 1290)],
        },
    },
    "STATE_MAZANDARAN": {
        "sections": {
            "turkmen": {"pocket": [(5355, 1200, 3)]},                                 # the Yomut of the Gorgan steppe
            "mazanderani": [(5301, 1232), (5309, 1243), (5216, 1211)],
        },
    },
    "STATE_HERAT": {
        "sections": {
            "pashtun": {"pocket": [(5510, 1352, 4)]},                                 # Farah and Sabzawar
            "persian": [(5497, 1318), (5490, 1280)],
        },
    },
    "STATE_BALKH": {
        "sections": {
            "turkmen": {"pocket": [(5560, 1225, 2)]},                                 # Andkhoy
            "uzbek": {"owners": ["MAI", "BUK"], "anchors": [(5650, 1230), (5680, 1222)]},   # Maimana, Balkh, Kunduz (Qataghan)
            "tajik": [(5740, 1220), (5780, 1230), (5760, 1200)],                      # Badakhshan
        },
    },
    "STATE_KABUL": {
        "sections": {
            "kho": {"owners": ["KAF"]},                                               # Kafiristan, independent until 1896
            "tajik": {"pocket": [(5675, 1260, 4)], "provinces": ["xA54030"]},         # Kohistan, the Shomali and Panjshir
            "hazara": {"pocket": [(5642, 1300, 3)]},                                  # Behsud
            "pashtun": [(5675, 1286), (5652, 1335), (5691, 1288)],
        },
    },
    "STATE_PASHTUNISTAN": {
        "sections": {
            "kho": {"owners": ["CHT"]},                                               # Chitral
            "panjabi": [(5760, 1300), (5770, 1330), (5750, 1345)],                    # Hindko Hazara and the Derajat
            "pashtun": [(5720, 1290), (5714, 1299), (5694, 1320), (5744, 1275)],
        },
    },
    "STATE_KANDAHAR": {
        "sections": {
            "hazara": {"pocket": [(5620, 1330, 2)]},                                  # Uruzgan
            "pashtun": [(5596, 1369), (5579, 1334), (5552, 1362)],
        },
    },

    # Near East region, reviewed against 1836
    "STATE_HUDAVENDIGAR": {
        "sections": {
            "greek": {"provinces": ["x34C810", "x31CD7B"]},                           # Kydonies-Edremit, and Kyzikos-Mudanya
            "turkish": [(4747, 1139), (4725, 1152), (4785, 1119)],
        },
    },
    "STATE_ANKARA": {
        "sections": {
            "kurdish": {"pocket": [(4965, 1155, 4)]},                                 # Dersim and the Malatya border
            "turkish": [(4836, 1137), (4896, 1172), (4910, 1145), (4874, 1158)],
        },
    },
    "STATE_ADANA": {
        "sections": {
            "armenian": {"provinces": ["x4DA0F1", "x7DD48B"]},                        # the autonomous mountaineers of Zeitun and Hadjin
            "turkish": [(4903, 1219), (4927, 1202), (4942, 1202), (4868, 1229)],
        },
    },
    "STATE_DIYARBAKIR": {
        "sections": {
            "armenian": {"provinces": ["x86D676", "x3CB54F", "xFB66D7"]},             # Kharput, Palu, Arapgir
            # the Nestorian tribes of Hakkari, and the Syriac Tur Abdin
            "assyrian": {"provinces": ["x510E91", "xC33C0F", "x00D000", "x9457C4"]},
            "mashriqi": {"provinces": ["xA090E0"]},                                   # Mardin
            "kurdish": [(5015, 1200), (4962, 1185), (4971, 1199), (5034, 1199)],
        },
        "convert": {"kurdish": {"assyrian": 0.1}},   # vanilla undercounts the Hakkari Nestorians
    },
    "STATE_PALESTINE": {
        "sections": {
            "bedouin": {"provinces": ["x136A0C", "xE0D060", "x0EC997"]},              # the Negev, joining Sinai's
            "mashriqi": [(4898, 1346), (4889, 1353), (4899, 1329)],
        },
    },
    "STATE_SYRIA": {
        "sections": {
            "bedouin": {"provinces": ["x3E0347", "xD1C9DA", "xE009D7", "x9AAC16"]},   # the Anazeh desert, Palmyra
            "mashriqi": [(4922, 1309), (4932, 1280), (4956, 1263)],
        },
        "convert": {"mashriqi": {"bedouin": 0.05}},
    },
    "STATE_ALEPPO": {
        "sections": {
            "kurdish": {"provinces": ["x7B5D3F"]},                                    # the Kurd Dagh
            "turkish": {"provinces": ["xECD96B", "x7125D6"]},                         # the Turkmen of Azaz, Kilis and Birecik
            "mashriqi": [(4951, 1244), (4921, 1271), (4918, 1249)],
        },
    },
    "STATE_BAGHDAD": {
        "sections": {
            "bedouin": [(5040, 1305), (5050, 1330), (5060, 1290), (5035, 1295)],     # the Shamiya and Anbar desert
            "mashriqi": [(5107, 1321), (5094, 1352), (5101, 1364), (5126, 1329), (5098, 1279)],
        },
    },

    # East Africa region, reviewed against 1836: vanilla's 1836 nations are the record
    "STATE_ZANZIBAR": {
        "sections": {
            "swahili": {"hub_ring": True, "provinces": ["x414325"]},                 # Zanzibar, Pemba and the Mrima coast towns
            "lacustrine_bantu": [(4960, 2210), (4965, 2300)],                         # the Zaramo, Zigua and Doe hinterland
        },
        "pops": {
            "nyamwezi": ["lacustrine_bantu"], "sukuma": ["lacustrine_bantu"], "bedouin": ["swahili"], "gujarati": ["swahili"],
        },
    },
    "STATE_LINDI": {
        "sections": {
            "yao": [(4970, 2350), (4985, 2340), (4950, 2360)],                        # the Yao of the Ruvuma
            "lacustrine_bantu": [(4941, 2248), (4935, 2325), (4852, 2311), (4900, 2230)],   # Hehe, Gogo, Sangu
        },
        "pops": {
            "makua": ["yao"], "chewa": ["yao"], "nyamwezi": ["lacustrine_bantu"],
        },
    },
    "STATE_MOCAMBIQUE": {
        "sections": {
            "swahili": {"owners": ["AGC", "TGI"]},                                    # the Angoche and Tungi sultanates
            "yao": [(4912, 2400), (4900, 2380), (4930, 2380)],                        # Niassa
            "chewa": [(4886, 2420), (4888, 2440)],                                    # the Lake Malawi shore
            "sena": [(4900, 2490), (4908, 2486)],                                     # the lower Zambezi
            "makua": [(4960, 2420), (4980, 2440), (5015, 2458), (4950, 2460), (4930, 2470)],
        },
        "pops": {
            "lomwe": ["makua"], "lacustrine_bantu": ["makua"], "portuguese": ["makua"],
        },
    },
    "STATE_TANGANYIKA": {
        "sections": {
            # vanilla's three eastern NYM provinces are outposts among the Gogo and Zigua
            "lacustrine_bantu": {"owners": ["KRG"], "provinces": ["xAEEF76", "xE5BCC5", "xF56448"]},   # Karagwe and the Haya
            "nyamwezi": {"owners": ["NYM"]},
            "maasai": {"owners": ["MSI"]},
            "sukuma": {"owners": ["SKM"]},
            "ruanda": {"owners": ["RWD"]},
            "rundi": {"owners": ["BRD"]},
        },
        "pops": {
            "luo": ["sukuma"],
        },
    },
    "STATE_KENYA": {
        "sections": {
            "kikuyu": {"owners": ["KKY"]},
            "swahili": {"owners": ["OMA", "MBS", "WTU"], "provinces": ["x5C1ADA"]},   # Mombasa, Malindi, Witu and the coast
            "oromo": {"owners": ["ORM", "SKY"]},                                      # the Orma and Sakuye
            "somali": {"owners": ["AJR", "AUL"]},                                     # the Ajuran and Aulihan
            "lacustrine_bantu": {"owners": ["MJK"]},                                  # the Mijikenda
        },
        "pops": {
            "maasai": ["kikuyu"], "bedouin": ["swahili"],
        },
    },
    "STATE_RIFT_VALLEY": {
        "sections": {
            "maasai": {"owners": ["MSI"]},
            "luo": {"owners": ["LUO"]},
            "nilotic": {"owners": ["TRK"]},                                           # the Turkana
        },
        "pops": {
            "kikuyu": ["maasai"],
        },
    },
    "STATE_UGANDA": {
        "sections": {
            "baganda": {"owners": ["BUG"]},
            "lacustrine_bantu": {"owners": ["BNY", "ANK"]},                           # Bunyoro and Ankole
            "luo": {"owners": ["ACH"]},                                               # the Acholi
        },
    },
    "STATE_KAZEMBE": {
        "sections": {
            "lunda": {"owners": ["KZM"]},                                             # Kazembe's Lunda kingdom
            "chewa": {"owners": ["MRV"]},
            "lacustrine_bantu": {"owners": ["BMB"]},                                  # the Bemba
        },
    },
    "STATE_ZAMBEZIA": {
        "sections": {
            "sena": {"owners": ["POR"]},                                              # the prazos of Sena, Tete and Quelimane
            "nguni": {"owners": ["MSK", "GZA"]},                                      # the Maseko Ngoni and Gaza
            "shona": {"owners": ["MNC", "MTP"]},                                      # Manica and Mutapa
        },
        "pops": {
            "swahili": ["sena"], "portuguese": ["sena"], "lacustrine_bantu": ["sena"],
        },
    },
    "STATE_LOURENCO_MARQUES": {
        "sections": {
            "tonga": {"provinces": ["x31033A"], "anchors": [(4896, 2657), (4839, 2715), (4880, 2620)]},   # the Tsonga coast
            "shona": {"pocket": [(4858, 2575, 8)]},                                   # the Ndau of the north
            "nguni": [(4868, 2675), (4834, 2669)],                                    # the Gaza Nguni
        },
    },
    "STATE_ERITREA": {
        "sections": {
            "afar": {"owners": ["AWS"]},                                              # Aussa
            "tigray": [(4980, 1757), (5002, 1750), (4947, 1723)],
        },
        "pops": {
            "somali": ["afar"], "bedouin": ["tigray"],
        },
    },
    "STATE_GONDER": {
        "sections": {
            "tigray": {"owners": ["TGR"]},
            "afar": {"owners": ["AWS"]},
            "oromo": {"pocket": [(4980, 1860, 5)]},                                   # the Wollo Oromo
            "amhara": [(4950, 1816), (4946, 1844), (4925, 1800), (4940, 1865)],       # Begemder, Gojjam, Qwara
        },
        "convert": {"kikuyu": "amhara"},          # vanilla's Gonder "Kikuyu" stand for the Agaw
    },
    "STATE_AMHARA": {
        "sections": {
            "oromo": {"owners": ["WLG", "BRN"]},                                      # Welega and the Borana
            "sidama": {"owners": ["HDY", "KFA", "OMO", "SDM", "WLT"]},               # Hadiya, Kaffa, Omo, Sidamo, Wolaita
            "luo": {"owners": ["ANU"]},                                               # the Anuak
        },
        "convert": {"kikuyu": "sidama"},
    },
    "STATE_OROMIA": {
        "sections": {
            "amhara": {"owners": ["SHW"]},                                            # Shewa
            "oromo": {"owners": ["HAR", "ARS"]},                                      # Harar and Arsi
            "somali": {"owners": ["OGD"]},                                            # the Ogaden
        },
        "convert": {"kikuyu": "oromo"},
    },

    # Southern Africa region, reviewed against 1836: vanilla's 1836 nations are the record, including the
    # trekker states (ORA, TRN), the Griqua (PHL, WBL), Mzilikazi's Ndebele (MTB) and the Ovambo (OVB)
    "STATE_CAPE_COLONY": {
        "sections": {
            "british": {"pocket": [(4522, 2908, 2)]},                                 # Cape Town
            "khoisan": {"owners": ["NAM"], "anchors": [(4520, 2840)]},                # Namaqualand and the Cederberg
            "boer": [(4545, 2895), (4595, 2908), (4580, 2870), (4560, 2850)],        # the Boland, Swellendam, George, the Karoo
        },
        "pops": {
            "sotho": ["khoisan"], "griqua": ["khoisan"],
        },
    },
    "STATE_EASTERN_CAPE": {
        "sections": {
            "xhosa": {"owners": ["XHO"]},
            "british": {"pocket": [(4696, 2894, 2), (4679, 2896, 2)]},                # Albany's 1820 settlers: Grahamstown, Port Elizabeth
            "boer": [(4656, 2879), (4645, 2850), (4670, 2860)],                       # Graaff-Reinet and Somerset
        },
        "pops": {
            "khoisan": ["boer"],
        },
    },
    "STATE_NORTHERN_CAPE": {
        "sections": {
            "griqua": {"owners": ["WBL"]},                                            # Griqualand
            "tswana": {"owners": ["TSW"]},
            "khoisan": {"owners": ["SAN"]},
            "boer": {"owners": ["SAF"]},                                              # the northern trekboer frontier
        },
        "pops": {
            "british": ["boer"], "xhosa": ["tswana"], "sotho": ["tswana"],
        },
    },
    "STATE_VRYSTAAT": {
        "sections": {
            "boer": {"owners": ["ORA"]},                                              # the trekkers beyond the Orange
            "griqua": {"owners": ["PHL"]},                                            # Philippolis
            "sotho": {"owners": ["BST"]},                                             # Moshoeshoe's Basotho
        },
        "pops": {
            "nguni": ["sotho"], "tswana": ["sotho"],
        },
    },
    "STATE_TRANSVAAL": {
        "sections": {
            "nguni": {"owners": ["MTB", "SWZ"]},                                      # Mzilikazi's Ndebele, Swaziland
            "boer": {"owners": ["TRN"]},
            "sotho": {"owners": ["PDI", "VND"]},                                      # the Pedi and Venda
        },
        "pops": {
            "zulu": ["nguni"], "shona": ["sotho"], "khoisan": ["sotho"],
        },
    },
    "STATE_ZULULAND": {
        "sections": {
            "zulu": {"owners": ["ZUL"]},
            "sotho": {"owners": ["BST"]},
        },
        "pops": {
            "xhosa": ["zulu"], "boer": ["zulu"],
        },
    },
    "STATE_HEREROLAND": {
        "sections": {
            "herero": {"owners": ["HRO"]},
            "khoisan": {"owners": ["SAN"]},
            "kavango_bantu": {"owners": ["OVB"]},                                     # the Ovambo kingdoms
        },
    },
    "STATE_BOTSWANA": {
        "sections": {
            "tswana": {"owners": ["TSW"]},
            "khoisan": {"owners": ["SAN"]},
            "kavango_bantu": {"owners": ["LZO"]},                                     # Barotse land on the Chobe
        },
        "pops": {
            "herero": ["tswana"], "nguni": ["tswana"],
        },
    },

    # Oceania region, reviewed against 1836: settlers only on vanilla's 1836 colony land (NSW, the Swan
    # River's WAS, South Australia's SAS); the Aboriginal nations hold the rest
    "STATE_NEW_SOUTH_WALES": {
        "sections": {
            "australian": {"owners": ["NSW"]},                                          # Sydney, the Hunter, Bathurst
            "aborigine": [(7312, 2819), (7368, 2913), (7413, 2791), (7462, 2820)],
        },
        "pops": {
            "irish": ["australian"], "scottish": ["australian"],
        },
    },
    "STATE_VICTORIA": {
        "sections": {
            "australian": {"owners": ["NSW"]},                                          # Port Phillip
            "aborigine": [(7312, 2914), (7335, 3015), (7365, 2952), (7417, 3028)],
        },
        "pops": {
            "irish": ["australian"], "scottish": ["australian"],
        },
    },
    "STATE_QUEENSLAND": {
        "sections": {
            "australian": {"owners": ["NSW"]},                                          # Moreton Bay
            "aborigine": [(7243, 2598), (7326, 2730), (7379, 2475), (7448, 2610)],
        },
        "pops": {
            "irish": ["australian"], "scottish": ["australian"],
        },
    },
    "STATE_SOUTH_AUSTRALIA": {
        "sections": {
            "australian": {"owners": ["SAS"]},                                          # Adelaide, founded 1836
            "aborigine": [(7038, 2746), (7128, 2774), (7199, 2745), (7268, 2728)],
        },
        "pops": {
            "irish": ["australian"], "scottish": ["australian"],
        },
    },
    "STATE_WESTERN_AUSTRALIA": {
        "sections": {
            "australian": {"owners": ["WAS"]},                                          # the Swan River colony
            "aborigine": [(6687, 2710), (6804, 2764), (6886, 2744), (6960, 2625)],
        },
        "pops": {
            "irish": ["australian"], "scottish": ["australian"],
        },
    },
    "STATE_NORTHERN_TERRITORY": {
        "sections": {
            "australian": {"owners": ["NSW"]},                                          # the Cobourg outposts
            "aborigine": [(7037, 2596), (7087, 2580), (7133, 2637), (7182, 2712)],
        },
        "pops": {
            "irish": ["australian"], "scottish": ["australian"],
        },
    },
    "STATE_HAWAIIAN_ISLANDS": {
        "sections": {
            "hawaiian": [(495, 1605)],
        },
        "convert": {"han": "hawaiian"},          # Chinese settlement in Hawaii began in the 1850s
    },

    # West Africa region, reviewed against 1836: vanilla's 1836 nations are the record (Jolof, Cayor and
    # the Serer kingdoms Wolof; Futa Toro, Bundu and Futa Jallon Fulbe; Kaabu, Mandinka and Susu Mande;
    # Kong Dyula and Senufo; Massina's river towns Songhai; the Kel Adagh, Kel Ataram and Air Tuareg)
    "STATE_SENEGAL": {
        "sections": {
            "wolof": {"owners": ["FRA", "JLF", "CAY", "SRR"]},                          # Saint-Louis, Goree, Jolof, Cayor, Sine-Saloum
            "fulbe": {"owners": ["FTR", "BND"]},                                        # Futa Toro, Bundu
            "mande": {"owners": ["SIL", "DIO", "KBU", "POR"]},                          # the Gambia, Casamance, Kaabu
        },
        "pops": {"bambara": ["mande"], "bidan": ["fulbe"]},
    },
    "STATE_GUINEA": {
        "sections": {
            "fulbe": {"owners": ["FTJ"]},                                               # Futa Jallon
            "mande": {"owners": ["MDK", "SSU", "KBU", "POR"]},
        },
        "pops": {"dyula": ["mande"]},
    },
    "STATE_SIERRA_LEONE": {
        "sections": {
            "afro_caribbean": {"owners": ["SIL"]},                                      # the Krio colony at Freetown
            "kissi": {"owners": ["TMN"]},                                               # Temne
            "mande": {"owners": ["MDK"]},                                               # Mende, Kono, Kuranko
        },
        "pops": {"equatorial_bantu": ["afro_caribbean"], "yoruba": ["afro_caribbean"], "british": ["afro_caribbean"], "fulbe": ["mande"]},
    },
    "STATE_LIBERIA": {
        "sections": {
            "afro_american": {"provinces": ["x0075FC"]},                                # Monrovia, the American Colonization Society's town
            "bassa": {"provinces": ["xDF8050", "xA17EB9"]},                             # Grand Bassa
            "kru": {"owners": ["KRU"], "provinces": ["xA94E67", "x4D5020"]},            # Sinoe and the Grebo at Cape Palmas
            "mande": {"owners": ["MDK"]},                                               # Vai, Gola, Kpelle, Loma, Mano
        },
        "pops": {"kissi": ["mande"]},
    },
    "STATE_WINDWARD_COAST": {
        "sections": {
            "mande": {"owners": ["KBD"]},                                               # Kabadougou (Odienne)
            "akan": {"owners": ["BLE"]},                                                # Baule
            "kru": {"owners": ["KRU"]},                                                 # Bete, Dida, We
        },
        "pops": {"dyula": ["mande"]},
    },
    "STATE_IVORY_COAST": {
        "sections": {
            "akan": {"owners": ["BLE", "AYI", "FRA"], "provinces": ["xE0C050", "x2F7E3F"]},  # Baule, Anyi, Assinie, Abron Gyaman
            "senufo": [(3962, 1885), (3978, 1905)],                                     # Korhogo, Ferkessedougou
            "dyula": [(4008, 1900), (4025, 1892)],                                      # Kong, Bouna
        },
    },
    "STATE_GOLD_COAST": {
        "sections": {
            "mossi": {"provinces": ["xF02A4B", "xAAFDFC", "xE797D7", "x925167", "x76AA0B", "x801552", "xD845A1",
                                    "xE80D2D", "x15B10C", "x961786", "xEC0AF9", "xFBC3B8"]},  # Mamprusi, Dagomba, Frafra, Wa
            "akan": [(4049, 1940)],                                                     # Ashanti, Gonja, the Fante coast
        },
        "convert": {"akan": {"mossi": 0.15}},
        "pops": {"ewe": ["akan"]},
    },
    "STATE_TOGO": {
        "sections": {
            "mossi": {"provinces": ["xEDF00C", "x162D0C", "xE8CC9C", "xE35197", "xAF65D3", "x87D283", "x938637"]},  # Moba, Kabye, Tem, Bassar
            "akan": {"provinces": ["xD6D784", "x51AD34"]},                              # Krachi and Buem, under Ashanti
            "ewe": {"owners": ["EWE"], "provinces": ["x8D0A5A", "xD10A98"]},
        },
        "convert": {"akan": {"mossi": 0.7}},     # vanilla makes northern Togo's Gur peoples Akan
        "pops": {"fon": ["ewe"], "fulbe": ["mossi"]},
    },
    "STATE_DAHOMEY": {
        "sections": {
            "fon": {"owners": ["DAH"]},
            "mande": {"owners": ["BRG"]},                                               # Borgu (vanilla's Bariba are Mande)
        },
        "pops": {"yoruba": ["fon"], "akan": ["fon"], "fulbe": ["mande"], "songhai": ["mande"]},
    },
    "STATE_VOLTA": {
        "sections": {
            "dyula": {"owners": ["KNG"]},                                               # Gwiriko, Kong's kingdom at Bobo-Dioulasso
            "fulbe": {"provinces": ["xA2539E", "xE652E3", "x5BB5E2", "x80BF3F"]},       # Liptako (Dori) and Jelgooji (Djibo)
            "mossi": [(4063, 1814)],
        },
        "pops": {"mande": {"dyula": 0.7, "mossi": 0.3}, "bambara": ["dyula"]},
    },
    "STATE_WESTERN_MALI": {
        "sections": {
            "mande": {"provinces": ["x7169E0", "x901121"], "anchors": [(3835, 1790), (3845, 1815), (3875, 1817)]},  # Gajaaga, Khasso, Bambouk, Kita, Manding
            "bambara": [(3870, 1765), (3905, 1775), (3930, 1790), (3950, 1765), (3899, 1819), (3935, 1812)],  # Kaarta, Beledougou, Bamako, Koulikoro
        },
        "pops": {"fulbe": {"bambara": 0.5, "mande": 0.5}},
    },
    "STATE_EASTERN_MALI": {
        "sections": {
            "fulbe": [(3994, 1797), (4020, 1760), (3985, 1765), (4040, 1745), (4010, 1785)],  # Massina: the delta, Hamdallahi, Djenne, Bandiagara
            "bambara": [(3959, 1813), (3945, 1790), (3985, 1812)],                      # Segou
            "senufo": [(3957, 1843), (3965, 1829), (3975, 1850)],                       # Kenedougou (Sikasso), the Minianka
            "mande": [(3920, 1850), (3915, 1838)],                                      # Wassoulou, Bougouni
        },
        "pops": {"mande": {"mande": 0.5, "fulbe": 0.25, "senufo": 0.25}},
    },
    "STATE_TIMBUKTU": {
        "sections": {
            "songhai": {"owners": ["MSN"]},                                             # the Niger bend from Timbuktu to Gao
            "tuareg": {"owners": ["ADG", "ATR"]},                                       # Kel Adagh, Kel Ataram
            "bidan": {"owners": ["RGB", "ADR", "OUA"]},
        },
        "pops": {"fulbe": ["songhai"], "mande": ["songhai"]},
    },
    "STATE_NIGER": {
        "sections": {
            "tuareg": {"owners": ["AIR", "DIN", "AJJ"]},                                # Kel Air, Kel Dinnik, Kel Ajjer
            "teda": {"owners": ["TBI"]},                                                # Tubu of Kawar and Djado
        },
        "pops": {"hausa": ["tuareg"], "fulbe": ["tuareg"]},
    },
    "STATE_OUTER_HAUSALAND": {
        "sections": {
            "songhai": [(4130, 1785), (4155, 1800), (4120, 1765)],                      # Zarma: Niamey, Dosso, Tillaberi
            "hausa": [(4212, 1790), (4255, 1785), (4294, 1798)],                        # Arewa, Gobir, Maradi, Damagaram
            "kanuri": [(4350, 1785), (4385, 1780), (4345, 1765)],                       # Bornu's Manga and Komadugu
            "tuareg": [(4192, 1743), (4237, 1741), (4275, 1752)],                       # the Sahel north of Tahoua
        },
        "convert": {"equatorial_bantu": {"hausa": 0.6, "songhai": 0.4}, "dyula": "songhai"},  # no Bantu or Dyula lived here
        "pops": {"*": ["hausa"]},
    },
    "STATE_HAUSALAND": {
        "sections": {
            "mande": {"owners": ["BRG"]},                                               # Borgu (Bussa, Kaiama)
            "yoruba": {"provinces": ["x80DF90", "x6F05D2"]},                            # Igbomina and the Okun Yoruba
            "equatorial_bantu": [(4222, 1900), (4240, 1893)],                           # Nupe
            "hausa": [(4214, 1814), (4200, 1850), (4240, 1840), (4232, 1872)],          # Sokoto, Gwandu, Kebbi, Zamfara
        },
    },
    "STATE_NIGERIA": {
        "sections": {
            "fulbe": [(4342, 1862), (4368, 1866), (4386, 1890), (4402, 1862)],          # the emirates: Bauchi, Gombe, Adamawa (Yola)
            "equatorial_bantu": [(4300, 1885), (4325, 1898), (4350, 1910), (4340, 1922), (4368, 1925)],  # Middle Belt: Jukun, Mumuye, Chamba
            "tiv": [(4308, 1924), (4318, 1936)],                                        # the Benue valley
        },
        "pops": {"hausa": ["fulbe"]},
    },
    "STATE_NIGER_DELTA": {
        "sections": {
            "ibibio": {"provinces": ["x255D8A", "x4D3C3A", "x8B459B", "x337660"]},      # Old Calabar (Efik), Ibibio
            "equatorial_bantu": {"provinces": ["x1B328B", "x016090", "x01A050", "x938816"]},  # vanilla's Ijaw: Bonny, Kalabari, Brass, Nembe
            "ibo": [(4258, 1965)],
        },
    },
    "STATE_BENIN": {
        "sections": {
            "yoruba": {"provinces": ["xE11C43", "xEC13AB"]},                            # Owo, Akoko
            "edo": {"provinces": ["xF1E4DA", "xCF11A0", "xB8FA68", "x7B4B80", "xBEF3BD"]},  # Benin, Esan, Etsako
            "tiv": {"provinces": ["x691E00", "xFF1D7C", "xD42491", "x8A898E"]},          # vanilla's Tiv here: Igala and Idoma
            "ibo": {"provinces": ["xEBFCB5", "xB3DBE6", "x6F99BE", "xC0E090"]},          # Ika, Nsukka, Abakaliki
        },
        "convert": {"fulbe": {"edo": 0.5, "tiv": 0.5}},   # no Fulbe settled south of Nupe in 1836
    },

    # Equatorial Africa region, reviewed against 1836: vanilla's 1836 nations are the record (Kongo,
    # Loango and Teke Bakongo; Bobangi Mongo; Kuba, Mangbetu and Lega Fluvian Bantu; the Luba empire and
    # the Hemba Luba; Lunda, Kazembe and the Chokwe Lunda; Kasanje's Imbangala and Luanda's Mbundu as
    # vanilla's Kavango Bantu; Fang, Duala, Bamum, Bagirmi and Wadai)
    "STATE_BAS_CONGO": {
        "sections": {
            "bakongo": {"owners": ["KON"], "anchors": [(4478, 2225), (4470, 2250)]},  # Kongo, and the Yaka on the Kwango
            "fluvian_bantu": [(4520, 2221), (4494, 2189), (4535, 2245)],                # the Kwilu: Mbala, Pende, Yansi
        },
        "pops": {"lunda": ["bakongo"]},          # the Yaka's Lunda-descended rulers
    },
    "STATE_CONGO": {
        "sections": {
            "mongo": {"owners": ["BOB"]},                                               # the Bobangi river traders
            "bakongo": {"owners": ["LNG", "TKE"]},                                      # Loango, the Teke
        },
        "pops": {"fluvian_bantu": ["mongo"]},
    },
    "STATE_KASAI": {
        "sections": {
            "luba": {"owners": ["LBA"]},
            "fluvian_bantu": {"owners": ["KBA"]},                                       # the Kuba kingdom
        },
        "pops": {"lunda": ["luba"]},
    },
    "STATE_CONGO_ORIENTALE": {
        "sections": {
            "azande": {"owners": ["ZND"]},
            "luba": {"owners": ["LBA", "HMB"]},                                         # the Luba empire's north, the Hemba
            "fluvian_bantu": {"owners": ["MNB", "LGA"]},                                # Mangbetu, Lega
        },
    },
    "STATE_KATANGA": {
        "sections": {
            "luba": {"owners": ["LBA"]},                                                # the Luba heartland, Upemba
            "lunda": {"owners": ["KZM", "LND"]},                                        # Kazembe, the Mwata Yamvo's Musumba
        },
        "pops": {"fluvian_bantu": {"luba": 0.5, "lunda": 0.5}},
    },
    "STATE_UBANGI_SHARI": {
        "sections": {
            "azande": {"owners": ["ZND"]},
            "equatorial_bantu": {"owners": ["DAK"]},                                    # vanilla's Banda, Gbaya and Ngbaka
        },
        "pops": {"sara": ["equatorial_bantu"]},
    },
    "STATE_NORTH_ANGOLA": {
        "sections": {
            "kavango_bantu": {"owners": ["POR"]},                                       # Luanda and the Mbundu of the Bengo, with the Portuguese
            "bakongo": {"owners": ["KON"]},
        },
    },
    "STATE_EAST_ANGOLA": {
        "sections": {
            "kavango_bantu": {"owners": ["KSN", "LZO"], "anchors": [(4520, 2460), (4580, 2440), (4560, 2490)]},  # Kasanje's Imbangala; Ngangela and Mbunda
            "lunda": {"owners": ["LND"], "anchors": [(4559, 2300), (4540, 2340), (4580, 2370)]},  # Lunda, and the Chokwe
            "ovimbundu": [(4499, 2384), (4480, 2410), (4490, 2440)],                    # Bie (Viye)
        },
    },
    "STATE_SOUTH_ANGOLA": {
        "sections": {
            "herero": {"owners": ["HRO"]},                                              # Kuvale and Herero of the Namib
            "kavango_bantu": {"owners": ["OVB"]},                                       # the Kwanyama Ovambo
            "ovimbundu": {"owners": ["OVM", "POR"]},                                    # Bailundo, Huambo; Benguela
        },
    },
    "STATE_GABON": {
        "sections": {
            "bakongo": {"owners": ["LNG"]},                                             # the Vili of Mayumba
            "fang": [(4395, 2086), (4360, 2070), (4385, 2110)],                         # Woleu-Ntem, the Ivindo
            "equatorial_bantu": [(4318, 2088), (4313, 2118), (4335, 2145), (4370, 2145)],  # Mpongwe, Orungu, the Ogooue and Ngounie
        },
        "convert": {"wolof": "equatorial_bantu"},  # no Senegalese lived here before the French
    },
    "STATE_SOUTH_CAMEROON": {
        "sections": {
            "equatorial_bantu": {"owners": ["DLA", "SIL", "POR"], "anchors": [(4418, 2038), (4405, 2010), (4300, 2030)]},  # Duala, Bioko, the Maka and Gbaya east
            "fang": [(4349, 2024), (4351, 2051), (4375, 2050), (4330, 2060)],          # Beti and Bulu: Yaounde, Ebolowa
        },
    },

    # Himalayas region, reviewed against 1836: Nepal's Terai Bihari and its high valleys Tibetan; Ladakh
    # and Baltistan Tibetan, the Gilgit and Yasin valleys (vanilla's Chitral land) Kho; the Arunachal hill
    # peoples, who answered to neither Tibet nor Assam; Qinghai's Mongol banners
    "STATE_HIMALAYAS": {
        "sections": {
            "bihari": {"provinces": ["xA228F8", "xC6D4A8", "xA5D1EB", "xCE4DAE", "xC1DA32", "x213060"]},  # the eastern and central Terai: Maithili, Bhojpuri
            "tibetan": {"provinces": ["x73C2C6", "x920B51", "x23C36A", "x11C815", "xE51929", "x218FFE"]},  # Humla, Dolpo, Mustang, Manang; Solukhumbu, Walung
            "nepali": [(6000, 1440)],
        },
        # vanilla's Tibetans here stand for the Tamang, Gurung, Magar, Rai and Limbu of the middle hills
        "pops": {"tibetan": {"tibetan": 0.3, "nepali": 0.7}},
    },
    "STATE_LHASA": {
        "sections": {"tibetan": [(6200, 1400)]},
        "convert": {"han": {"tibetan": 0.9}},      # the Qing garrison and traders were a few thousand
    },
    "STATE_NGARI": {
        "sections": {"tibetan": [(6000, 1350)]},
        "convert": {"han": "tibetan", "kachin": "tibetan"},   # no Han or Kachin lived in western Tibet
    },
    "STATE_KASHMIR": {
        "sections": {
            "kashmiri": {"owners": ["KAS"]},                                            # the Vale of Kashmir
            "tibetan": {"owners": ["LAD"]},                                             # Ladakh, Zanskar, Baltistan
            "kho": {"owners": ["CHT"]},                                                 # Gilgit, Hunza, Yasin
        },
        "pops": {"pashtun": ["kho"]},
    },
    "STATE_QINGHAI": {
        "sections": {
            "mongol": [(6190, 1215), (6250, 1235), (6320, 1210), (6365, 1205)],         # the Khoshut banners of Tsaidam and Koko Nor
            "tibetan": [(6395, 1262), (6330, 1300), (6250, 1310), (6180, 1300), (6400, 1320)],  # Amdo, Golog, Yushu
        },
        "convert": {"kazak": "mongol"},           # Kazakhs reached Qinghai only in the 1930s
    },
    "STATE_EASTERN_HIMALAYAS": {
        "sections": {
            "tibetan": {"owners": ["BHU", "SIK"], "provinces": ["xADDE52", "x83DFE3", "xA5D54A", "x373402", "x8FE067"]},  # Bhutan, Sikkim, Tawang, Pemako
            "kachin": {"provinces": ["x186F38", "xA1341A", "x525CC9"]},                 # Mishmi, Singpho and Khamti of the Lohit
            "naga": [(6225, 1460), (6250, 1450)],                                       # vanilla's Naga here: Nyishi, Apatani, Adi
        },
        "convert": {"nepali": "tibetan", "tibetan": {"naga": 0.12, "kachin": 0.04}},  # Nepali settlers came from the 1860s
        "pops": {"assamese": ["naga"]},
    },

    # Indonesia region, reviewed against 1836 (no Dutch or Portuguese land: their pops live with the peoples
    # around them): Batak in the Toba, Karo, Simalungun and Mandailing highlands; Malay sultanates on the
    # Borneo coasts and the Dayak inland; the Lanfang kongsi Hakka; Bali and Lombok Balinese; the Moro
    # sultanates, the Lumad and the unconquered Igorot; Ilocos and Cagayan Ilocano
    "STATE_ACEH": {
        "sections": {
            "batak": {"provinces": ["x4F7793", "x30AED9", "x616150", "x9A7E0B", "x388ABB", "xE3CB2E", "x60E050"]},  # Simalungun, Toba, Tapanuli
            "sumatran": [(6290, 1995), (6348, 2025)],                                   # Aceh, Deli and Langkat
        },
    },
    "STATE_NORTH_SUMATRA": {
        "sections": {
            "batak": {"provinces": ["xA0CEED", "x4E9BC1", "xD2D88C"]},                  # Mandailing and Angkola
            "sumatran": [(6410, 2110)],                                                 # Minangkabau, Siak, Jambi
        },
    },
    "STATE_SOUTH_SUMATRA": {
        "sections": {"sumatran": [(6480, 2190)]},
        "convert": {"batak": "sumatran"},          # vanilla's Batak here are Palembang's and Lampung's highlanders
    },
    "STATE_WEST_BORNEO": {
        "sections": {
            "hakka": {"owners": ["LAN"]},                                               # the Lanfang kongsi at Mandor
            "bornean": {"owners": ["SMB", "PON"], "provinces": ["x76E306", "xA67A6E", "xC29C28", "xD735DB"]},  # Sambas, Pontianak, Sukadana
            "dayak": [(6646, 2116), (6640, 2145), (6620, 2090)],                        # the Kapuas interior
        },
    },
    "STATE_EAST_BORNEO": {
        "sections": {
            "bornean": {"provinces": ["xEA35E9", "xDB778E", "xE9E984", "xDF0BCF", "x496AEF", "x9C48FE", "x9B7A4D", "xD5155A", "x4D4D9B",
                                      "x13DD1D", "xC03A53", "xA57C37", "xCC69E2", "xF6BB4E", "xAC440F", "x9F4941", "xDFE51D", "x018070"]},  # Banjar, Kutai, Bulungan coasts
            "dayak": [(6720, 2120), (6700, 2060), (6740, 2080)],                        # Ngaju, Kenyah, Kayan
        },
    },
    "STATE_NORTH_BORNEO": {
        "sections": {
            "moro": {"owners": ["SUL"]},                                                # Sulu's Sandakan coast
            "bornean": {"provinces": ["x91B40F", "x278E1E", "x762FBA", "xC65120", "x6FEE71", "xFC8025", "xF2BC79", "x9E0616", "x800170",
                                      "xFB18B8", "x965EF0", "x763646", "xB689E6", "xC531AE"]},  # Brunei's coast, Kuching to Sabah
            "dayak": [(6660, 2040), (6720, 2020), (6750, 1990)],                        # Iban, Kayan, Kadazan, Murut
        },
        "pops": {"bornean": {"bornean": 0.8, "moro": 0.2}},
    },
    "STATE_SUNDA_ISLANDS": {
        "sections": {
            "balinese": {"owners": ["BAL"]},                                            # Bali, and Lombok under Karangasem
            "moluccan": [(6850, 2320), (6930, 2310)],
        },
    },
    "STATE_WESTERN_NEW_GUINEA": {
        "sections": {
            "moluccan": {"pocket": [(7072, 2130, 3)]},                                  # Tidore's rajas of Raja Ampat
            "melanesian": [(7150, 2200)],
        },
    },
    "STATE_MINDANAO": {
        "sections": {
            "moro": {"owners": ["MGD", "SUL"]},                                         # Maguindanao, the Lanao sultanates, Sulu
            "visayan": {"owners": ["PHI"]},                                             # Misamis, Butuan, Zamboanga
            "lumad": {"owners": ["MND"]},
        },
        "pops": {"filipino_mestizo": ["visayan"], "spanish": ["visayan"], "bornean": ["moro"]},
    },
    "STATE_LUZON": {
        "sections": {
            "moro": {"owners": ["SUL"]},                                                # southern Palawan
            "lumad": {"provinces": ["xECF5E9", "x63FA56", "xE173C4"]},                  # the Igorot of the Cordillera, unconquered
            "ilocano": {"provinces": ["x5ED347", "xD2AEEB", "x1C8BCF", "xF4CD9C", "xCDE626", "x795BD8", "xEB310E", "x95102A"]},  # Ilocos, Cagayan
            "tagalog": [(6865, 1768)],
        },
        "convert": {"ilocano": {"lumad": 0.1}},   # vanilla's 12k Lumad undercount the Igorot
    },

    # Indochina region, reviewed against 1836: vanilla's 1836 nations (Burma, the Shan, the Kuki-Chin,
    # Chiang Mai, Luang Prabang, Champasak, the Tai of Sip Song Chau Tai, the Degar highlanders) and the
    # peoples inside the big kingdoms: the Kachin hills, the Mon and Karen of Lower Burma, Siam's Pattani
    # Malays, the Lao and Khmer of Isan, the Khmer Krom, the Tay of Viet Bac
    "STATE_KACHIN": {
        "sections": {
            "kachin": [(6315, 1450), (6340, 1490), (6330, 1515)],                       # the Kachin hills, independent in 1836
            "burmese": [(6280, 1500), (6265, 1540), (6300, 1540)],
        },
        "convert": {"burmese": {"kachin": 0.1}},
        "pops": {"shan": ["burmese"], "thai": ["burmese"]},
    },
    "STATE_SHAN_STATES": {
        "sections": {
            "karen": {"pocket": [(6300, 1655, 2)]},                                     # Karenni, the Red Karen states
            "shan": [(6330, 1600)],
        },
    },
    "STATE_MANDALAY": {
        "sections": {
            "lushai": {"owners": ["KKI"]},                                              # the Chin hills
            "burmese": {"owners": ["BUR"]},
        },
    },
    "STATE_ARAKAN": {
        "sections": {
            "lushai": {"owners": ["KKI"]},                                              # the Chin of the Arakan Yoma
            "burmese": {"owners": ["BIC"]},                                             # vanilla's Rakhine are Burmese
        },
        "pops": {"bengali": ["burmese"]},
    },
    "STATE_PEGU": {
        "sections": {
            "mon": {"provinces": ["xB13330", "xC2EA2C", "xC9BBA0"]},                    # Martaban, Thaton, Pegu
            "karen": {"provinces": ["x1FD921", "xCF7060"]},                             # the Karen hills east of the Sittang
            "burmese": [(6270, 1710)],
        },
    },
    "STATE_TENASSERIM": {
        "sections": {
            "mon": {"provinces": ["xFE3639"]},                                          # Amherst and Kyaikkami
            "karen": {"provinces": ["x9381F1", "xB36203", "x3911C1"]},                  # the Dawna hills
            "burmese": {"owners": ["BIC"]},                                             # Tavoy and Mergui
            "malay": {"provinces": ["x9E6CEE", "xBE9208", "x8000B0", "xA060D0", "xFB4ADA"]},  # Pattani, Siam's Malay vassal
            "thai": {"owners": ["SIA"]},                                                # Chumphon, Surat, Nakhon Si Thammarat, Songkhla
        },
    },
    "STATE_CHIANG_MAI": {
        "sections": {
            "shan": {"provinces": ["x2C97B1", "x94A916", "x507060", "xB17111"]},        # Mae Hong Son, Fang
            "lao": {"provinces": ["xABF7A2", "xFBF0A4", "x88EF9B"]},                    # the principality of Nan
            "thai": [(6350, 1680)],                                                     # Chiang Mai, Lamphun, Lampang, Phrae
        },
    },
    "STATE_NAKHON_RATCHASIMA": {
        "sections": {
            "khmer": {"pocket": [(6462, 1776, 3)]},                                     # Surin, Buriram, Sisaket
            "thai": [(6420, 1785), (6405, 1755), (6400, 1800)],                         # Korat
            "lao": [(6450, 1720), (6480, 1750), (6430, 1700)],                          # the Khorat plateau
        },
    },
    "STATE_MEKONG": {
        "sections": {
            "champa": {"owners": ["DGR"]},                                              # vanilla's Degar: the Central Highlands
            "khmer": {"provinces": ["x4080B0", "x474B0B", "x4923A3", "x223DD3"]},        # the Khmer Krom of the western delta
            "vietnamese": [(6539, 1856)],
        },
    },
    "STATE_TONKIN": {
        "sections": {
            "lao": {"owners": ["SCT"]},                                                 # the Black and White Tai
            "zhuang": {"provinces": ["x70B09F", "xD49EE0", "x32BFFB", "xCF906A", "xC37AF1"]},  # the Tay and Nung of Viet Bac
            "vietnamese": [(6502, 1621)],
        },
        "convert": {"vietnamese": {"zhuang": 0.05}},
        "pops": {"miao": ["zhuang"]},
    },
    "STATE_ANNAM": {
        "sections": {"vietnamese": [(6520, 1700)]},
        "convert": {"miao": "champa"},            # vanilla's Annam Hmong stand for the Cham and the highlanders
    },

    # South China region, reviewed against 1836 (all Qing land; vanilla's minority pops place the peoples):
    # Kham Tibetans and the independent Liangshan Yi in Sichuan; Yi, Dai and Zhuang in Yunnan; the Miao
    # of Qiandongnan and Xiangxi and Guizhou's Bouyei; the Hakka of Gannan, western Fujian and Jiaying;
    # Teochew and Hainanese Min; Guangxi's Zhuang; Taiwan's unconquered mountain peoples
    "STATE_SICHUAN": {
        "sections": {
            "tibetan": [(6360, 1340), (6380, 1400), (6400, 1360), (6350, 1300)],       # Kham and Amdo: Garze, Ngawa
            "yi": [(6419, 1456), (6440, 1470), (6400, 1470)],                           # Liangshan, the free Nuosu
            "han": [(6473, 1383), (6490, 1420), (6460, 1350), (6450, 1415)],            # the Sichuan basin
        },
    },
    "STATE_YUNNAN": {
        "sections": {
            "shan": {"pocket": [(6395, 1598, 4), (6332, 1540, 2)]},                     # the Tai Lue of Sipsongpanna, the Dehong Tai
            "zhuang": [(6485, 1572)],                                                   # Wenshan
            "yi": [(6415, 1525), (6430, 1565), (6400, 1550)],                           # Chuxiong, the Ailao and Honghe hills
            "han": [(6444, 1529), (6375, 1514), (6450, 1505), (6367, 1469)],            # Kunming, Dali, Qujing, Lijiang
        },
        "convert": {"yue": "shan"},               # vanilla's Yunnan Cantonese stand for the Dai
        "pops": {"miao": ["zhuang"]},
    },
    "STATE_GUIZHOU": {
        "sections": {
            "miao": [(6575, 1480), (6560, 1465)],                                       # Qiandongnan
            "zhuang": [(6505, 1515), (6530, 1510), (6560, 1505)],                       # the Bouyei, and the Dong
            "han": [(6525, 1486), (6520, 1450), (6490, 1460), (6461, 1473)],            # Guiyang, Zunyi, Zhaotong
        },
        "convert": {"yue": "zhuang", "han": {"miao": 0.1}},   # no Cantonese lived here; vanilla undercounts the Miao
    },
    "STATE_HUNAN": {
        "sections": {
            "miao": {"pocket": [(6600, 1440, 5)]},                                      # Xiangxi: Fenghuang, Jishou, Huayuan
            "han": [(6676, 1455), (6629, 1425), (6650, 1480)],
        },
        "convert": {"yue": "han"},
    },
    "STATE_JIANGXI": {
        "sections": {
            "hakka": [(6722, 1516), (6740, 1500), (6705, 1500)],                        # Gannan
            "han": [(6737, 1427), (6713, 1470), (6770, 1440)],
        },
    },
    "STATE_FUJIAN": {
        "sections": {
            "hakka": [(6766, 1514), (6755, 1495)],                                      # Tingzhou and Longyan
            "min": [(6797, 1517), (6796, 1453), (6779, 1541), (6800, 1490)],
        },
    },
    "STATE_SHAOZHOU": {
        "sections": {
            "min": {"provinces": ["x242A48", "xF070E0", "xEA597E", "x40D43A", "xD2A4C7"]},  # Chaozhou, Shantou (Teochew), Haifeng and Lufeng (Hoklo)
            "yue": {"provinces": ["xEAB2D0", "x845B19", "x31B061", "xE6F815", "x8D6A1E", "xB03161"]},  # Qingyuan, Zengcheng, Huizhou's coast, Xin'an
            "hakka": [(6732, 1545), (6698, 1561), (6683, 1530)],                        # Jiaying, Heyuan, Shaoguan
        },
        "convert": {"han": "min"},                # vanilla's Han here stand for the Teochew
    },
    "STATE_GUANGDONG": {
        "sections": {
            "zhuang": {"provinces": ["xDC137A", "x62BF42"]},                            # the Li of inner Hainan
            "min": {"provinces": ["xF0B061", "x85E0D4", "x156AC0", "xA92B88", "xCB457A", "x30B0E0"]},  # Leizhou and Hainan's coasts
            "yue": [(6668, 1556), (6624, 1589), (6640, 1560)],
        },
        "pops": {"miao": {"zhuang": 0.3, "yue": 0.7}},
    },
    "STATE_GUANGXI": {
        "sections": {
            "han": [(6600, 1510), (6668, 1500), (6635, 1495)],                          # Guilin, and the Hunan border
            "zhuang": [(6556, 1576), (6571, 1544), (6510, 1560), (6530, 1590), (6592, 1538)],  # Nanning, Hechi, Baise, Liuzhou
            "yue": [(6630, 1570), (6610, 1590), (6650, 1555), (6625, 1545), (6650, 1530)],  # Wuzhou, Yulin, Pingle, the coast
        },
    },
    "STATE_FORMOSA": {
        "sections": {
            "yuanzhumin": {"provinces": ["x7070E0", "x44797F"]},                        # the mountains and the east coast, outside Qing rule
            "min": [(6845, 1560)],
        },
    },

    # North India region, reviewed against 1836: vanilla's 1836 states (Nagpur, Bastar, Berar, Rewah, Orchha,
    # Jhansi, Surguja, Gwalior, Indore, Bhopal, Awadh, Garhwal, the Sikh hill country, Assam, Manipur, the
    # Naga and Khasi hills, Tripura and the Kuki) and British land by language; no British sections
    "STATE_CENTRAL_PROVINCES": {
        "sections": {
            "oriya": {"pocket": [(5982, 1612, 2)]},                                     # Sambalpur
            "gondi": {"owners": ["BAS"], "anchors": [(5930, 1598), (5955, 1585), (5965, 1576)]},  # Bastar; Mandla, Seoni, Balaghat
            "marathi": {"owners": ["HYD"], "anchors": [(5885, 1618), (5905, 1632), (5860, 1625)]},  # Berar; Nagpur, Wardha, Chanda
            "chhattisgarhi": [(5946, 1622), (5962, 1605), (5975, 1628)],                # Raipur, Bilaspur
            "bundeli": [(5880, 1545), (5910, 1560), (5930, 1573), (5860, 1590)],        # Saugor, Damoh, Jubbulpore, Hoshangabad
        },
        "pops": {"deccani": ["marathi"], "telegu": ["gondi"], "hindustani": ["bundeli"], "bageli": ["bundeli"]},
    },
    "STATE_BUNDELKHAND": {
        "sections": {
            "bageli": {"owners": ["BAG"]},                                              # Rewah
            "chhattisgarhi": {"owners": ["SUR"]},                                       # Surguja
            "bundeli": {"owners": ["BUN", "JHN"]},                                      # Orchha, Jhansi
        },
        "pops": {"avadhi": ["bundeli"], "hindustani": ["bundeli"], "gondi": ["chhattisgarhi"]},
    },
    "STATE_MALWA": {
        "sections": {
            "bundeli": [(5880, 1485), (5875, 1505)],                                    # Gwalior's Gird, Narwar, Chanderi
            "rajput": [(5804, 1560), (5829, 1563), (5868, 1563), (5840, 1540)],         # the Malwa plateau: Ujjain, Indore, Bhopal
        },
        "pops": {"marathi": ["rajput"], "pathan": ["rajput"]},
    },
    "STATE_AWADH": {
        "sections": {
            "avadhi": {"owners": ["AWA"]},
            "bihari": {"owners": ["BIC"]},                                              # Benares, Ghazipur, Azamgarh, Gorakhpur: Bhojpuri
        },
        "pops": {"hindustani": ["avadhi"]},
    },
    "STATE_AGRA": {
        "sections": {
            "pahari": {"owners": ["GAR"], "provinces": ["xAD283F", "x733AB7", "xF15B70"]},  # Garhwal and Kumaon
            "hindustani": [(5914, 1443)],
        },
    },
    "STATE_HILL_PUNJAB": {
        "sections": {
            "pahari": {"owners": ["GAR"], "provinces": ["x8FF69F", "x251424", "xF202E0", "x59BBCE", "xE0C455", "x572FB9", "xA98EF8",
                                                      "xE31B4E", "xD52082", "x3264B7"]},  # Jammu, Kangra, Chamba, Kullu, Mandi, the Simla hills
            "panjabi": [(5808, 1393)],
        },
    },
    "STATE_ASSAM": {
        "sections": {
            "naga": {"owners": ["NGA", "MGH"]},                                         # the Naga hills, the Khasi and Garo hills
            "manipuri": {"owners": ["MNP"]},
            "lushai": {"owners": ["TIP", "KKI"]},                                       # Tripura, the Lushai hills
            "assamese": {"owners": ["BIC", "ASM"]},                                     # Kamrup, Cachar; Purandar Singha's Upper Assam
        },
        "pops": {"bengali": {"assamese": 0.6, "lushai": 0.4}},
    },

    # South India region, reviewed against 1836: the Nizam's Hyderabad by language (Marathwada, Telangana,
    # the Kannada south-west, the Deccani capital); the southern Maratha country and Bellary Kannada;
    # Jeypore and Ganjam Oriya; Kurnool's nawabs; Jaffna and the east coast Tamil. No European sections:
    # Goa, Pondicherry and Tranquebar go to the peoples around them
    "STATE_HYDERABAD": {
        "sections": {
            "deccani": {"pocket": [(5877, 1709, 3)]},                                   # Hyderabad city, the Nizam's court
            "marathi": [(5820, 1650), (5850, 1665), (5863, 1691), (5830, 1680)],        # Marathwada: Aurangabad, Parbhani, Nanded
            "kannada": [(5849, 1725), (5840, 1740), (5865, 1738)],                      # Gulbarga, Raichur
            "telegu": [(5903, 1679), (5900, 1655), (5920, 1700), (5895, 1725)],         # Telangana: Warangal
        },
    },
    "STATE_BOMBAY": {
        "sections": {
            "kannada": {"provinces": ["xED0654", "x405FB4", "x052B29", "xD070A0", "x11B0A0"]},  # Belgaum, Dharwar, Bijapur, North Kanara
            "marathi": [(5769, 1710)],
        },
        "convert": {"sindi": "marathi"},          # Sindhis came to Bombay in 1947
    },
    "STATE_KURNOOL": {
        "sections": {
            "deccani": {"owners": ["KNO"]},                                             # the Nawabs of Kurnool
            "kannada": {"provinces": ["xF46AEC", "x669373", "x461A00"]},                # Bellary, Adoni
            "telegu": [(5880, 1770)],
        },
        "pops": {"pathan": ["deccani"]},
    },
    "STATE_CIRCARS": {
        "sections": {
            "oriya": {"owners": ["JEY"], "provinces": ["xF8BB81", "x73B187"]},          # Jeypore, Ganjam
            "telegu": [(5961, 1710)],
        },
        "convert": {"tamil": "telegu"},           # no Tamils lived in the Northern Circars
        "pops": {"gondi": ["oriya"], "chhattisgarhi": ["oriya"]},
    },
    "STATE_CEYLON": {
        "sections": {
            "tamil": {"provinces": ["x8D6FA8", "xC23350", "x602050"]},                  # Jaffna, Trincomalee, Batticaloa
            "sinhala": [(5930, 1940)],
        },
        "pops": {"mashriqi": ["tamil"]},          # vanilla's Moors, Tamil-speaking Muslims
    },

    # ---------------------------------------------------------------- Europe: Jewish shtetls and German colonies
    # Ashkenazi and East German pockets in the states of the old Russian and Austrian empires where
    # they are at least 1.5% of the pops, sized by that share (states split above have theirs there).
    "STATE_BUKOVINA": {
        "sections": {
            "ukrainian": {"provinces": ["x7E6263", "x31A0A0"]},           # Czernowitz and the north
            "romanian": {"provinces": ["x00A7F4", "xFFCCDA", "x067DF0"]},                       # Suceava and the south
        },
        "pops": {
            "polish": ["ukrainian"], "ashkenazi": ["ukrainian"],
            "south_german": ["romanian"], "szekely": ["romanian"], "hungarian": ["romanian"],
        },
    },
    "STATE_SAMARA": {
        "sections": {
            "east_german": {"pocket": [(5205, 796, 4)]},
            "kazak": {"owners": ["KZH"]},                                             # the Junior Juz's land by Orenburg
            "bashkir": {"pocket": [(5335, 775, 3)]},                                  # the Orenburg Bashkirs, joining Ufa's
            "russian": [(5234, 766)],
        },
    },
    "STATE_SARATOV": {
        "sections": {
            "east_german": {"provinces": ["x36696F", "x5DC7DF", "x5DFE91"]},          # Volga German colonies, on the Samara border
            "russian": [(5136, 809)],
        },
    },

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
            "berber": {"provinces": ["xE445EF", "x60B040", "xB98CBC", "xA0F040"]},   # the Middle Atlas
            "maghrebi": [(3950, 1300), (3978, 1283)],                                 # Fez, Meknes, Rabat and the Gharb
        },
    },
    # Algeria in 1836 spoke Arabic on the coast, the plains and the high plateaus (Mascara, Tlemcen, Medea,
    # Setif, Constantine, the Hodna and the Ziban); Berber survived in Kabylia, the Aures, the Ouarsenis
    # and the Ksour mountains.
    "STATE_ORAN": {
        "sections": {
            "berber": {"provinces": ["xA07040", "x465605", "xBCA418"]},              # the Ksour mountains, Ain Sefra
            "maghrebi": [(4078, 1257), (4095, 1270), (4066, 1272), (4096, 1305)],     # Oran, Mascara, Tlemcen
        },
        "pops": {
            "sephardic": ["maghrebi"], "turkish": ["maghrebi"], "french": ["maghrebi"], "bambara": ["maghrebi"],
        },
    },
    "STATE_ALGIERS": {
        "sections": {
            # Great Kabylia east of Algiers, the Bibans, and the Ouarsenis and Zaccar in the west
            "berber": {"provinces": ["xD14DAC", "xFEE41A", "x20EF40", "x5ACA8F", "xCB898B", "x9D893C",
                                     "xF151FD", "xD9F21C", "x7E5293"]},
            "maghrebi": [(4163, 1232), (4156, 1246), (4168, 1272), (4146, 1290), (4130, 1237)],  # Algiers, the Mitidja, Medea, Djelfa
        },
        "pops": {
            "sephardic": ["maghrebi"], "turkish": ["maghrebi"], "french": ["maghrebi"], "bambara": ["maghrebi"],
        },
    },
    "STATE_CONSTANTINE": {
        "sections": {
            # Little Kabylia: the Ait Abbas (vanilla's AIT), Bougie, Djidjelli and the Babors; the Chaoui Aures
            "berber": {"owners": ["AIT"],
                       "provinces": ["x8090DF", "xB5486B", "xDF1F38", "x137E91", "x3AD789", "x01D0A0", "x8FFB18", "x0C42E2"]},
            # Constantine, Bone, Tebessa, the Setif plains, the Hodna and the Ziban
            "maghrebi": [(4243, 1244), (4271, 1224), (4280, 1257), (4252, 1289), (4206, 1290), (4238, 1227)],
        },
        "convert": {"berber": {"maghrebi": 0.4}},   # vanilla makes the beylik 81% Berber; the plains tribes were Arabic-speaking
        "pops": {
            "sephardic": ["maghrebi"], "turkish": ["maghrebi"], "french": ["maghrebi"], "bambara": ["maghrebi"],
        },
    },
    "STATE_AL_RIF": {
        "sections": {
            "berber": {"provinces": ["xFA1C92", "xDFB040", "xCA9F75"]},              # the Rif mountains and Melilla's Guelaya
            "maghrebi": [(3963, 1256), (3976, 1268)],                                 # Tangier, Tetouan and the Jbala
        },
    },
    "STATE_TUNISIA": {
        "sections": {
            "berber": {"provinces": ["xBFD021"], "pocket": [(4320, 1365, 3)]},                                  # Djerba and the Matmata
            "maghrebi": [(4310, 1260)],
        },
    },
    "STATE_TRIPOLI": {
        "sections": {
            "berber": {"provinces": ["x00AA38", "x67758E", "x68DB95"], "pocket": [(4360, 1360, 5)]},   # the Jebel Nafusa, and Berber-speaking Ghadames
            "maghrebi": [(4397, 1334), (4370, 1335), (4420, 1340), (4345, 1340)],    # Tripoli and the coast
            "bedouin": [(4450, 1380), (4500, 1400), (4400, 1400), (4476, 1379), (4320, 1396)],
        },
    },
    # Libya: vanilla's 1836 nations are the record (Tubu TBI, Zuwaya ZWY, Kel Ajjer AJJ, Fezzan FZN)
    "STATE_LIBYA": {
        "sections": {
            "teda": {"owners": ["TBI"]},                                              # the Tubu of the south (Kufra until the 1840s)
            "berber": {"pocket": [(4586, 1420, 2)]},                                  # the Awjila and Jalu oases, Berber-speaking
            "maghrebi": {"pocket": [(4557, 1351, 2), (4604, 1335, 1)]},               # Benghazi and Derna
            "bedouin": [(4581, 1350), (4600, 1400), (4560, 1450), (4620, 1500), (4640, 1380)],   # the Sa'adi tribes, the Zuwaya
        },
        # Cyrenaica was overwhelmingly Bedouin: its towns were small and Awjila had a few thousand people
        "convert": {"maghrebi": {"bedouin": 0.6}, "berber": {"bedouin": 0.8}},
    },
    "STATE_LIBYAN_DESERT": {
        "sections": {
            "tuareg": {"owners": ["AJJ"]},                                            # the Kel Ajjer at Ghat
            "teda": {"owners": ["TBI"]},                                              # the Tubu
            "bedouin": {"owners": ["FZN", "ZWY"]},                                    # the Fezzan and the Zuwaya
        },
        "pops": {
            "equatorial_bantu": ["bedouin"],
        },
    },
    "STATE_MATRUH": {
        "sections": {
            "berber": {"pocket": [(4692, 1425, 1)]},                                  # the Siwa oasis
            "misri": [(4729, 1376), (4760, 1385), (4775, 1400), (4750, 1420)],       # towards Alexandria
            "bedouin": [(4667, 1369), (4695, 1366), (4710, 1367), (4700, 1400), (4730, 1450), (4760, 1460)],
        },
    },
    "STATE_SINAI": {
        "sections": {
            "misri": [(4840, 1385), (4860, 1382), (4838, 1400)],                     # El Arish and the canal side
            "bedouin": [(4860, 1410), (4870, 1430), (4850, 1420)],                   # the interior and the south
        },
        "pops": {
            "mashriqi": ["misri"], "sudanese": ["misri"],
        },
    },
    # Bedouin pockets in the Sahara and the Sahel, sized by their share of the pops
    "STATE_INNER_MOROCCO": {
        "sections": {
            "maghrebi": {"provinces": ["xF05E87", "x9BC3AC", "x8FBBB6", "xE95985"]},  # Oujda and the Oriental
            "bidan": {"provinces": ["x0FA44F", "x4DE76B", "x53C5EF", "x88C527", "x8ACEDE",
                                    "x8DCD09", "x9E582E", "xE80E2E", "xF414B2"]},  # the lower Draa: Tekna country
            "berber": [(3950, 1360)],                                                # the Atlas, Tafilalt and the Draa oases
        },
        "pops": {
            "haratin": ["berber"], "bambara": ["maghrebi"],
            "bedouin": ["maghrebi"],             # the Maqil Arabs lived among the Moroccans, not apart
        },
    },
    "STATE_SAHARA": {
        "sections": {
            "berber": {"provinces": ["x008A0A", "x089FF7", "x09EC6F", "x1394B1", "x140607", "x14609F",
                                    "x1536CA", "x15CED1", "x1783CF", "x1F9883", "x21FC64", "x22310B",
                                    "x26E9E9", "x2757FF", "x2F7181", "x30682F", "x324E1C", "x34AD8A",
                                    "x350758", "x392DB3", "x3CE25A", "x3DB617", "x3ED67E", "x43B410",
                                    "x45AF53", "x46B89E", "x46E750", "x4D3500", "x4E4DA2", "x56A6B3",
                                    "x576379", "x5BFB7A", "x5C8A53", "x5D9B60", "x5E233D", "x608478",
                                    "x612632", "x62BD11", "x664938", "x6ACC2E", "x6B03DA", "x6B176D",
                                    "x6B4D57", "x6F0047", "x6F252B", "x6F3580", "x6F3C24", "x6FE134",
                                    "x70B47F", "x70E367", "x722A5A", "x7671DB", "x787F3A", "x7B1E9F",
                                    "x7D22DF", "x7FFDB1", "x84DB6C", "x8620D7", "x8C2F34", "x8E4559",
                                    "x90DB5E", "x99086B", "x9D6371", "xA070C0", "xA0EF80", "xA36636",
                                    "xA47565", "xA6304D", "xA72BE2", "xA7699B", "xABE890", "xAF2A9E",
                                    "xB302E6", "xB677A1", "xB8E7BE", "xBAB376", "xBC6F72", "xBE98F2",
                                    "xC3E15F", "xC6BC56", "xC6FE2D", "xC77157", "xCAF0B7", "xCB9DD1",
                                    "xCD571A", "xCD590D", "xD00F23", "xD52495", "xD8F876", "xD9E02B",
                                    "xDCCCCD", "xDF4666", "xDF5706", "xE2CBA3", "xE681C0", "xE73DD2",
                                    "xE9333D", "xEA702A", "xEC5208", "xECF7EE", "xED2BE3", "xEE6630",
                                    "xF0463F", "xF22659", "xF31A7A", "xF3E4D6", "xF91B1F", "xFB0014",
                                    "xFB74D4", "xFC812A", "xFEBBD3", "xFFC5B4"]},   # the Mzab and the Touat oases
            "bidan": {"provinces": ["x027E4D", "x1BA6EA", "x1D8677", "x25C6FB", "x266167", "x28D510",
                                    "x2F0B76", "x3060E3", "x32A024", "x332062", "x38C9BC", "x3D43DE",
                                    "x3F7038", "x41B2D7", "x45B81D", "x4905B4", "x4B6139", "x583802",
                                    "x5DBB0F", "x607001", "x64CB6B", "x6FBC7D", "x8271D9", "x83E080",
                                    "x87A998", "x94395E", "xAA9218", "xADB0EB", "xB0F0C0", "xB86099",
                                    "xBF24DC", "xC95D24", "xCC3665", "xD9F265", "xDB8955", "xE52497",
                                    "xEA3DEC", "xF5DC2E", "xF80EB2"]},   # Reguibat and Tekna country
            "bedouin": {"provinces": ["x0909F9", "x0C3DF6", "x0CBB1C", "x14928D", "x2394D5", "x2DDAD8",
                                    "x338330", "x346936", "x3C6419", "x41B92E", "x475AC0", "x495F26",
                                    "x49FA10", "x57B315", "x5F5B45", "x609CF6", "x65727B", "x657367",
                                    "x7793B1", "x7E04B9", "x869692", "x9C5EBC", "xA059A1", "xAFADA4",
                                    "xB0086E", "xC46661", "xC72FCD", "xCF7973", "xE6014A", "xEDEECD",
                                    "xFE3526"]},   # the Chaamba
        },
        "pops": {
            "haratin": ["berber"],
        },
    },
    "STATE_EAST_SAHARA": {
        "sections": {
            "tuareg": {"provinces": ["x009C77", "x00DBCD", "x00EEEA", "x0111E0", "x01B101", "x01D8C5",
                                    "x02D341", "x030D3A", "x050E11", "x080040", "x08EFD1", "x0D1A14",
                                    "x0D88A2", "x0E724B", "x0E9A6B", "x129251", "x142FF9", "x14D1B4",
                                    "x15D6C8", "x166616", "x18297C", "x1AA1B0", "x1BB153", "x1BDA61",
                                    "x1CA3FC", "x1DC48F", "x205920", "x212B65", "x23E76E", "x2432FD",
                                    "x299F9A", "x29EC27", "x2A383E", "x2BEBA7", "x2D52AF", "x2E7AED",
                                    "x3129F9", "x31F0C0", "x321FBF", "x323DED", "x333668", "x3418CE",
                                    "x38156A", "x382239", "x3939A8", "x3A0A41", "x3B18D1", "x3BD60C",
                                    "x3CA4E9", "x3ED0EE", "x4185C5", "x434333", "x44C2B6", "x47BC2A",
                                    "x4A5AA8", "x4C8CD5", "x4CC886", "x4DF1D7", "x4E9EE4", "x4EBEAD",
                                    "x4EFBB3", "x4F745C", "x516F08", "x519ED7", "x527BDF", "x528EA9",
                                    "x531A8F", "x56B4C3", "x57F67D", "x587872", "x5AA1D2", "x5B4F2E",
                                    "x5B5BC7", "x5BE8F0", "x5D52C8", "x5D6827", "x5D7C20", "x5E2D7B",
                                    "x6128D2", "x6607B5", "x69F831", "x6C003A", "x6CDBA0", "x6E3BD1",
                                    "x6EB17D", "x6FA0A6", "x7000EE", "x718472", "x723DCD", "x75B43E",
                                    "x773BE4", "x7823EC", "x7CB41E", "x7E044B", "x7E0C0C", "x809060",
                                    "x80CA07", "x810990", "x826411", "x831768", "x8544DE", "x8698D9",
                                    "x8735C5", "x873702", "x889BE5", "x8B4F55", "x8CBB09", "x8FAA7B",
                                    "x903031", "x90D020", "x92297B", "x94ADDB", "x9B3B5E", "x9D0416",
                                    "xA135BD", "xA206B7", "xA4A134", "xA4ED68", "xA68480", "xA7C676",
                                    "xA81959", "xA84AB9", "xA8E858", "xAA6179", "xAB8FF8", "xABB300",
                                    "xACBA82", "xAD5729", "xAE14E1", "xB019F4", "xB02F76", "xB17D4F",
                                    "xB32A1B", "xB4BF69", "xBB3F7B", "xBDC56D", "xBECCF9", "xBF938D",
                                    "xC025CF", "xC72015", "xC8B4A8", "xCB828A", "xCBE5F1", "xCC6CE1",
                                    "xCE7361", "xD014D8", "xD08147", "xD0EE2D", "xD2B058", "xD3FB1F",
                                    "xD50155", "xD8BF99", "xD9F238", "xDC7482", "xE122A0", "xE279A0",
                                    "xE37F76", "xE959DC", "xE9B604", "xEA906E", "xEBDC0B", "xEC2F1F",
                                    "xEE08B6", "xF07118", "xF25AA3", "xF30208", "xF7AA89", "xF8D6B9",
                                    "xF97F78", "xFA8E8D", "xFC03CD", "xFF55DD"]},   # the Ahaggar, Ajjer and Ifoghas Tuareg
            "berber": {"provinces": ["x17B5D5", "x35846A", "x35A004", "x3C36A2", "x4050A0", "x40C34C",
                                    "x46E6AB", "x4C1AA1", "x683A56", "x8C02C7", "x8E3794", "x92685C",
                                    "x99404C", "x9B0D73", "xA0F080", "xA6DDD2", "xB79FAD", "xB80798",
                                    "xB9A662", "xB9AF30", "xB9E99C", "xBAD421", "xBD40F6", "xC8C1F2",
                                    "xCD4F3F", "xD0827C", "xDBB4E7"]},   # Touggourt and the Oued Righ
            "bedouin": {"provinces": ["x00F82C", "x040FB0", "x06AD38", "x075A58", "x07AA74", "x0C3495",
                                    "x0D2EFA", "x121445", "x1278FB", "x1CD9D7", "x1E1A4F", "x1EFFAC",
                                    "x1F568B", "x28569B", "x2A051C", "x2EF0DE", "x2F448D", "x315D65",
                                    "x332D15", "x374D72", "x3B9BCE", "x422CE2", "x449CD7", "x5480D1",
                                    "x54A9C4", "x58A662", "x5A8EA2", "x5BE9E8", "x5D99A9", "x7438DB",
                                    "x764CC4", "x79C694", "x7C9235", "x7FF932", "x810724", "x83134F",
                                    "x8C7B4B", "x8E81A6", "x904CD5", "x90D0A0", "x95997D", "x969764",
                                    "x99252D", "x9AEE6E", "xA70B58", "xADC02B", "xAEA4F5", "xB36DB1",
                                    "xB36EF6", "xB8C8DB", "xB99ECE", "xBB8D82", "xBEE5D4", "xC41901",
                                    "xC721E2", "xC74F00", "xCC9974", "xD0AD00", "xD466BA", "xD54C2F",
                                    "xD55E0D", "xD79F61", "xD8CB3A", "xDFF227", "xE35CC8", "xE9AB3F",
                                    "xEB67B9", "xEB915D", "xECF140", "xEDAF33", "xEEC9F1", "xF29DC7",
                                    "xF7139E"]},   # the Chaamba
        },
        "pops": {
            "maghrebi": ["berber"], "sephardic": ["berber"],
        },
    },
    "STATE_EGYPTIAN_DESERT": {
        "sections": {
            "bedouin": {"impassable": True, "pocket": [(4700, 1480, 29)]},
            "misri": [(4832, 1575)],
        },
    },
    "STATE_UPPER_EGYPT": {
        "sections": {
            "bedouin": {"pocket": [(4870, 1460, 2)]},                                 # the north, across from Sinai
            "misri": [(4844, 1512)],
        },
    },
    "STATE_CHAD": {
        "sections": {
            "bedouin": {"provinces": ["x05157F", "x0ED3DF", "x14F30B", "x1B9B38", "x2FF27D", "x313F1F",
                                    "x378621", "x3B5C8C", "x3C103D", "x3C839E", "x4EECCF", "x5090E0",
                                    "x52FC22", "x5BE279", "x5E906B", "x5E999C", "x6AA8EC", "x7520C5",
                                    "x95B8A3", "x9C076E", "x9CFD89", "xABB94D", "xACA2EB", "xADD845",
                                    "xAEED98", "xB08C7E", "xB56846", "xB6CA51", "xC04D21", "xC78AC9",
                                    "xCA5315", "xD04469", "xD3A1E4", "xEC4EA1", "xF1E8A3", "xF87030",
                                    "xFB24F5", "xFDD8D2", "xFE3A82"]},   # Batha (Wadai's, 1836)
            "kanuri": {"owners": ["BOR"]},                                            # the Kanembu by the lake, Bornu's in 1836
            "teda": [(4500, 1640), (4440, 1760)],                                    # Tibesti, Borkou, Ennedi and Kanem
        },
        "pops": {"fur": ["bedouin"], "equatorial_bantu": ["bedouin"]},            # Batha's Bulala and Kouka
    },
    "STATE_WADDAI": {
        "sections": {
            "bedouin": {"pocket": [(4470, 1825, 6)]},   # Salamat and Missiriya, by Batha
            "baguirmi": {"owners": ["BOR"], "anchors": [(4446, 1860), (4441, 1843), (4455, 1875)]},  # Bagirmi (Massenya), the Kotoko towns
            "fur": [(4588, 1816), (4545, 1830), (4520, 1855)],                       # Wadai's Maba
            "sara": [(4494, 1890), (4465, 1912), (4530, 1905)],                      # the Sara, Bagirmi's raiding ground
        },
        "pops": {"equatorial_bantu": ["sara"]},
    },
    "STATE_DARFUR": {
        "sections": {
            "bedouin": {"pocket": [(4705, 1675, 12)]},   # the north-east desert
            "sudanese": {"pocket": [(4665, 1872, 5)]},   # the Baggara Arabs of the south: Rizeigat, Habbaniya, Ta'aisha
            "fur": [(4703, 1860), (4672, 1829), (4649, 1843)],
        },
        # vanilla's Darfur Dinka lived south of the Bahr el Arab; the Baggara were undercounted
        "convert": {"dinka": "sudanese", "fur": {"sudanese": 0.1}},
    },
    "STATE_EQUATORIA": {
        "sections": {
            "luo": {"pocket": [(4747, 1893, 4)]},                                     # the Shilluk kingdom by Malakal
            "nilotic": {"owners": ["TPS"], "pocket": [(4815, 1994, 4)]},              # the Toposa, and the Bari at Gondokoro
            "nuer": {"owners": ["NUE"]},
            "dinka": {"owners": ["DNK"]},
            "fur": [(4680, 1895), (4700, 1905), (4655, 1900)],                       # Dar Fertit: Kresh, Banda, Bongo
            "azande": [(4680, 1990), (4720, 1990), (4650, 1975), (4660, 1945), (4700, 1955), (4640, 1930)],   # the Zande kingdoms
        },
        "pops": {
            "nuba": ["dinka"], "sudanese": ["dinka"],
        },
    },
    "STATE_NORTH_CAMEROON": {    # by Lake Chad
        "sections": {
            "bedouin": {"pocket": [(4408, 1874, 1)]},
            "fulbe": {"pocket": [(4401, 1893, 6)]},                                  # the Ngaoundere lamidate (Garoua and Maroua lie in Nigeria's Adamawa)
            "equatorial_bantu": [(4423, 1905), (4403, 1920), (4380, 1930), (4340, 1960)],  # Gbaya, Tikar, Bamum, the Kirdi
        },
        "pops": {"kanuri": ["fulbe"]},
    },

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
            "sudanese": [(4740, 1760), (4790, 1760), (4740, 1814), (4785, 1813), (4725, 1850)],  # El Obeid, the north, the Baggara west
            "nuba": [(4775, 1850), (4800, 1855), (4820, 1845)],                       # the Nuba mountains
            "dinka": [(4730, 1892), (4760, 1892), (4790, 1890), (4815, 1885)],       # the Bahr el Arab, Abyei
        },
    },
    "STATE_BLUE_NILE": {
        "sections": {
            "bedouin": {"pocket": [(4900, 1715, 4)]},                                 # the Butana
            "sudanese": [(4836, 1739), (4866, 1771), (4926, 1740), (4890, 1720), (4850, 1790), (4880, 1800),
                         (4900, 1780), (4905, 1840)],                                # Khartoum, the Gezira, Kassala, Sennar, the Funj
            "nuba": [(4830, 1840), (4855, 1850), (4880, 1862)],                      # the hills east of the White Nile
            "dinka": [(4830, 1890), (4850, 1900), (4875, 1900)],                     # the Upper Nile: Shilluk, Dinka, Nuer
        },
        "pops": {
            "nuer": ["dinka"], "beja": ["sudanese"], "misri": ["sudanese"],
        },
    },

    # ---------------------------------------------------------------- Arabia and Mesopotamia
    "STATE_HEDJAZ": {
        "sections": {
            "yemenite": {"pocket": [(5065, 1710, 3)]},                               # the far south of Asir
            "mashriqi": {"hub_ring": True},                                          # Medina, Jeddah, Mecca and the towns
            "bedouin": [(4950, 1450), (5000, 1500), (5050, 1480), (5080, 1580), (5100, 1650), (5030, 1620),
                        (4980, 1560), (5060, 1690)],                                 # the countryside
        },
        "pops": {
            "sudanese": ["mashriqi"], "circassian": ["mashriqi"], "sephardic": ["mashriqi"],
        },
    },
    "STATE_TRANSJORDAN": {
        "sections": {
            "mashriqi": {"provinces": ["x720E3F"], "anchors": [(4910, 1350), (4905, 1370)]},   # Ajloun and Salt
            "bedouin": {"provinces": ["x32C1E8", "x599378", "xE050E0"], "anchors": [(4930, 1360), (4930, 1385)]},
        },
    },
    "STATE_MOSUL": {
        "sections": {
            "assyrian": {"provinces": ["xA2BD38"], "anchors": [(5095, 1235), (5090, 1225)]},  # the Nineveh plain
            "kurdish": [(5110, 1220), (5125, 1235), (5107, 1257), (5122, 1255), (5130, 1270)],
            "mashriqi": {"provinces": ["x07BB1D", "x2090E0"],
                         "anchors": [(5071, 1244), (5065, 1260), (5085, 1270)]},      # Mosul and the Jazira
        },
        "pops": {
            "armenian": ["assyrian"], "sephardic": ["assyrian"],
            "turkish": ["kurdish"], "circassian": ["kurdish"], "lacustrine_bantu": ["kurdish"],
            "bedouin": ["mashriqi"],
        },
    },
    "STATE_DEIR_EZ_ZOR": {
        "sections": {
            "kurdish": {"provinces": ["xCE5C9A"], "anchors": [(4990, 1225), (5015, 1228)]},
            "assyrian": [(5045, 1225), (5055, 1240)],                                # the Khabur
            "mashriqi": {"provinces": ["x1B437C"],
                         "anchors": [(5019, 1285), (5000, 1260), (5040, 1265), (4985, 1250)]},  # the Euphrates
        },
    },
    "STATE_BASRA": {
        "sections": {
            "bedouin": {"provinces": ["x00F060", "x68C89A", "x7CAD29"],
                        "anchors": [(5130, 1360), (5135, 1395), (5150, 1420)]},      # the western desert
            "mashriqi": [(5151, 1379), (5157, 1336), (5175, 1360), (5190, 1400), (5189, 1426)],
        },
    },
    "STATE_YEMEN": {
        "sections": {
            # the settled Wadi Hadramawt (Shibam, Seiyun, Tarim) and Mukalla, in the Kathiri and Qu'aiti lands
            "yemenite": {"pocket": [(5212, 1755, 5)], "anchors": [(5150, 1760)]},
            # the edge of the Empty Quarter (from x75D341 north), the Hadramawt plateau tribes and Mahra
            "bedouin": {"provinces": ["x75D341", "x0B9A27", "x5F3582", "xCF61E1", "x3D86FC", "x90602A", "x8BF4B8",
                                      "x346541", "x2A9E89", "xC790E8", "xDFA579", "x299C0F", "x02B35C", "x8D121D", "x37058F",
                                      "xAD1CE2"],
                        "pocket": [(5280, 1720, 11)]},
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
            "french": {"provinces": ["x3FE149"], "pocket": [(4170, 970, 2)]},                                  # the Bourbonnais, the north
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
            "romanian": {"provinces": ["x50F5CB", "x7763F3", "xD9E021", "x7F25CD", "xB06121"]},  # Tulcea, the delta, Constanta
            "bulgarian": {"provinces": ["x316021", "x940C8D", "xA3D7CE"]},           # Silistra, Dobrich, Balchik
        },
        "pops": {
            "ukrainian": ["romanian"],
            "turkish": {"romanian": 0.25, "bulgarian": 0.75},
        },
    },
    "STATE_DELVIDEK": {
        "sections": {
            "hungarian": {"pocket": [(4525, 990, 2)]},                                 # the western Batschka
            "serb": [(4551, 991)],
        },
        "pops": {
            "south_german": ["hungarian"],
        },
    },
    "STATE_TRANSDANUBIA": {
        "sections": {
            "south_german": {"provinces": ["x30A020", "xA709B7"]},                    # West Hungary, on the Austrian border
            "hungarian": [(4518, 943)],
        },
    },
    "STATE_EAST_SWITZERLAND": {
        "sections": {
            "north_italian": {"provinces": ["x11C0E0"]},                              # Ticino
            "alemannic": [(4300, 940)],
        },
    },
    "STATE_MAURITANIA": {
        "sections": {
            "fulbe": {"provinces": ["x21A0F5", "x2A22CB", "x313645", "x6566A0", "xB03040", "xF0F041"]},   # Futa Toro
            "haratin": {"provinces": ["x1E38D7", "x1EF394", "x2CBC0B", "x32772F", "x329F39", "x3548BF",
                                    "x3BA23E", "x465B23", "x46C022", "x4F74DF", "x58E2C6", "x6796ED",
                                    "x6D5D50", "x6DFD32", "x7030C0", "x74063E", "x824A63", "x8E8C95",
                                    "xABD39E", "xB070C0", "xB0EE2C", "xB274BE", "xB6F68E", "xBE4407",
                                    "xC41F5C", "xCBCD11", "xD10873", "xD1C794", "xD2ED35", "xDC457A",
                                    "xEF3040", "xFBDBB8"]},   # Trarza and Brakna, the river country
            "bidan": {"provinces": ["x0D57A1", "x0EF47B", "x13CA97", "x153541", "x17D963", "x1A4167",
                                    "x1C026D", "x1F8376", "x26AAF6", "x3A6183", "x49B20E", "x5F17D5",
                                    "x5F1D19", "x727FA1", "x799C35", "x891E75", "x8EDE46", "x9A8160",
                                    "x9DAADE", "xA5D3E6", "xAC39A0", "xB0CEA1", "xB47854", "xB55389",
                                    "xC492B5", "xD34BB3", "xDF05DC", "xE7FC7D", "xF1E6C3", "xFB39E4",
                                    "xFF05E2"]},   # the north
        },
    },
    "STATE_INNER_MAURITANIA": {
        "sections": {
            "haratin": {"pocket": [(3905, 1623, 4)]},                                   # the Adrar oases
            "mande": {"pocket": [(3847, 1744, 30)]},                                    # the Soninke south
            "bidan": [(3880, 1600)],
        },
    },
    "STATE_ALASKA": {
        "sections": {
            "russian": {"pocket": [(1035, 614, 2)]},                                  # Novo-Arkhangelsk (Sitka)
            # Inupiat on the North Slope and Kotzebue Sound, Yupik on the Bering coast,
            # Aleut and Alutiiq on the Alaska Peninsula, the Aleutians and Kodiak
            "inuit": [(500, 150), (650, 150), (800, 150), (350, 170), (290, 230), (300, 330), (320, 420), (340, 480),
                      (420, 560), (360, 620), (300, 680), (230, 730), (440, 620)],
            # the interior, Cook Inlet, and Tlingit country in the south-east
            "athabaskan": [(550, 330), (700, 330), (800, 260), (500, 420), (650, 450), (800, 420), (690, 520),
                           (1000, 580), (1050, 650)],
        },
    },
    "STATE_YUKON_TERRITORY": {
        "sections": {
            "inuit": [(950, 190), (1050, 200)],                                       # Inuvialuit on the Beaufort coast
            "athabaskan": [(1000, 350), (950, 450), (1100, 450), (1050, 280)],
        },
        "convert": {
            "athabaskan": {"inuit": 0.05},       # vanilla has no Inuit here
        },
    },
    "STATE_NORTHWEST_TERRITORIES": {
        "sections": {
            # Inuvialuit and Copper Inuit: the Arctic coast and the islands
            "inuit": [(1150, 170), (1250, 190), (1400, 200), (1550, 210), (1700, 230), (1300, 80), (1450, 70),
                      (1600, 80), (1750, 130)],
            "athabaskan": [(1250, 350), (1400, 380), (1550, 420), (1700, 450), (1300, 480), (1200, 300)],  # the Dene
        },
        "convert": {
            "athabaskan": {"inuit": 0.25},
        },
    },
    "STATE_ZACATECAS": {
        "sections": {
            "mexican": [(1757, 1564)],                                               # a mestizo mining state in 1836
        },
        "convert": {
            "nahua": "mexican",
        },
    },
    "STATE_DURANGO": {
        "sections": {
            "oodham": [(1670, 1500), (1675, 1530), (1680, 1555)],                    # the Tepehuan of the Sierra Madre
            "mexican": [(1720, 1510), (1730, 1540), (1740, 1500), (1710, 1555)],
        },
        "pops": {
            "afro_caribeno": ["mexican"],
        },
    },
    "STATE_VERACRUZ": {
        "sections": {
            "nahua": [(1865, 1610), (1875, 1625), (1888, 1638), (1955, 1688), (1975, 1690)],  # the Huasteca, Totonacapan, the Sotavento
            "mexican": [(1894, 1650), (1910, 1660), (1925, 1672), (1937, 1685)],     # Xalapa, Veracruz, Orizaba, Cordoba
        },
        "convert": {
            "mexican": {"nahua": 0.35},          # vanilla has only Mexicans here; the countryside was indigenous
        },
    },
    "STATE_BAJA_CALIFORNIA": {
        "sections": {
            "mexican": [(1575, 1540), (1588, 1555), (1562, 1520)],                   # La Paz and the Cape
            "oodham": [(1460, 1360), (1490, 1400), (1520, 1450), (1545, 1490)],      # the Yuman peoples of the north and centre
        },
        "pops": {
            "afro_caribeno": ["mexican"],
        },
    },

    # ---------------------------------------------------------------- South America, reviewed against 1836
    "STATE_ANTIOQUIA": {    # Antioquia, the Caribbean coast, the Choco and the Colombian Guajira
        "sections": {
            "guajiro": {"provinces": ["xF2F0CC", "xC564C3", "x49C3E3"]},              # the independent Wayuu of the Guajira
            "afro_caribeno": [(2340, 1910), (2345, 1950), (2350, 1985)],             # the Choco, the Pacific mining country
            "north_andean": [(2380, 1930), (2420, 1960), (2380, 1870), (2410, 1900), (2440, 1880)],
        },
        "pops": {
            "afro_caribeno": {"afro_caribeno": 0.5, "north_andean": 0.5},
            "muisca": ["north_andean"],
        },
    },
    "STATE_ZULIA": {
        "sections": {
            "guajiro": {"provinces": ["x9EB190", "xAF5192"]},                          # the Venezuelan Guajira
            "north_andean": [(2490, 1880)],
        },
    },
    "STATE_BOLIVAR": {      # Venezuelan Guayana and the Orinoco
        "sections": {
            "north_andean": [(2600, 1890), (2650, 1880), (2700, 1900), (2670, 1920), (2720, 1925)],  # the Llanos and Angostura on the Orinoco
            "amazonian": [(2650, 1990), (2700, 2030), (2620, 2050), (2600, 2000), (2690, 1965), (2580, 2060)],  # south of the Orinoco
        },
    },
    "STATE_LOS_RIOS": {     # Chile from the Maule south
        "sections": {
            "south_andean": [(2440, 2945), (2460, 2960), (2445, 2980)],              # Concepcion and the Chilean north
            "patagonian": [(2450, 3010), (2440, 3040), (2465, 3025)],                # the Mapuche south of the Biobio
        },
    },

    # ---------------------------------------------------------------- Brazil's south-east, reviewed against 1836
    "STATE_MINAS_GERAIS": {
        "sections": {
            # the gold and diamond districts and the Zona da Mata: Brazil's largest slave population
            "afro_brazilian": [(3060, 2560), (3080, 2580), (3110, 2590), (3120, 2565), (3045, 2545), (3095, 2555)],
            "brazilian": [(3050, 2470), (3100, 2470), (2960, 2540), (2990, 2580), (3030, 2615), (3000, 2500)],  # the sertao, the Triangulo, the south
            "amazonian": [(3150, 2500), (3165, 2480), (3140, 2525)],                 # the Botocudo forests of the Rio Doce
        },
        "add_pops": {
            "amazonian": 10000,                  # vanilla has no Botocudo
        },
    },
    "STATE_RIO_DE_JANEIRO": {   # Rio de Janeiro and Espirito Santo
        "sections": {
            "brazilian": {"pocket": [(3106, 2624, 2)]},                                  # the Corte, Rio city
            "afro_brazilian": [(3150, 2580), (3170, 2540), (3190, 2520), (3110, 2620)],  # the coffee and sugar country
        },
    },
    "STATE_SAO_PAULO": {
        "sections": {
            "afro_brazilian": [(3050, 2610), (3065, 2625), (3040, 2600), (3005, 2610)],  # the Paraiba valley and Campinas
            "paulista": [(3015, 2635), (2990, 2650), (3030, 2650), (2985, 2620)],    # Sao Paulo, Sorocaba and the coast
            "amazonian": [(2940, 2600), (2950, 2580), (2945, 2630), (2960, 2610)],   # the Kaingang and Oti west
        },
        "pops": {
            "tupinamba": ["amazonian"],
        },
        "add_pops": {
            "amazonian": 5000,
        },
    },
    "STATE_SANTA_CATARINA": {
        "sections": {
            "sulista": [(2970, 2735), (2960, 2760), (2950, 2720), (2975, 2770)],     # Desterro and the Azorean coast, Lages
            "guarani": [(2900, 2740), (2920, 2760), (2895, 2725)],                   # the Kaingang and Xokleng forests
        },
        "add_pops": {
            "guarani": 5000,
        },
    },
    "STATE_TUCUMAN": {
        "sections": {
            "quechua": {"pocket": [(2600, 2775, 6)]},                                 # Quichua-speaking Santiago del Estero
            "platinean": [(2540, 2760)],
        },
        "pops": {
            "afro_caribeno": ["platinean"],
        },
        "convert": {
            "platinean": {"quechua": 0.12},      # the Santiagueno countryside spoke Quichua
        },
    },
}
