"""
The nations the spawn panel can place, and each kind's starting technology and laws.
Edit these lists, then rerun _tools/render_flags.py (if panel entries changed) and the generator.

  recognised    - recognised centralised states (technology based on vanilla Great Britain)
  unrecognised  - unrecognised centralised states (technology based on vanilla Great Qing, about half
                  as much); they colonise twice as fast as recognised ones
  decentralised - the culture-based tags made by the generator, the only countries on the map at
                  game start (based on vanilla decentralised African nations such as Hehe and Maasai)

The game is played as an observer: the panel opened by the button under the Ledger places the
POTENTIAL_NATIONS (with their own borders) and the SINGLES (one province, to colonise the world).

"technologies": every technology a kind starts with researched (recognised and unrecognised nations
        get theirs when they are placed). A potential nation can give its own list instead.
"laws": the law in each law group (one per group; the comment names the group). A group left out
        keeps the game's default. Potential nations give their own laws; singles use SINGLE_LAWS.
"effects": extra vanilla scripted effects run at start or when placed (e.g. native conscription).
"tax_level": very_low / low / medium / high / very_high, or None for the game default.
"""

# Laws of singles, by kind (potential nations give their own laws). SINGLE_REPUBLICS and the slavery
# rules below adjust them per tag.
SINGLE_LAWS = {
    "recognised": {"laws": [
        "law_professional_army",             # army_model
        "law_appointed_bureaucrats",         # bureaucracy
        "law_freedom_of_conscience",         # church_and_state
        "law_national_supremacy",            # citizenship
        "law_wealth_voting",                 # distribution_of_power
        "law_interventionism",               # economic_system
        "law_religious_schools",             # education_system
        "law_right_of_assembly",             # free_speech
        "law_monarchy",                      # governance_principles
        "law_charitable_health_system",      # health_system
        "law_anti_strike_laws",              # labour_associations
        "law_tenant_farmers",                # land_reform
        "law_migration_controls",            # migration
        "law_professional_navy",             # navy_model
        "law_dedicated_police",              # policing
        "law_women_own_property",            # rights_of_women
        "law_per_capita_based_taxation",     # taxation
        "law_protectionism",                 # trade_policy
        "law_poor_laws",                     # welfare
        "law_slavery_banned",                # slavery
    ]},
    "unrecognised": {"laws": [
        "law_appointed_bureaucrats",         # bureaucracy
        "law_freedom_of_conscience",         # church_and_state
        "law_subjecthood",                   # citizenship
        "law_autocracy",                     # distribution_of_power
        "law_traditionalism",                # economic_system
        "law_censorship",                    # free_speech
        "law_monarchy",                      # governance_principles
        "law_serfdom",                       # land_reform
        "law_closed_borders",                # migration
        "law_land_based_taxation",           # taxation
        "law_canton_system",                 # trade_policy
    ]},
}

# Singles of these tags are republics, not monarchies: the law replaces their law set's governance law.
# Seeded with every vanilla 1836 republic; add any tag a monarchy makes no sense for.
SINGLE_REPUBLICS = {
    "ARG": "law_presidential_republic",
    "BHU": "law_presidential_republic",
    "BOL": "law_presidential_republic",
    "BRE": "law_presidential_republic",
    "CHL": "law_presidential_republic",
    "CIR": "law_parliamentary_republic",
    "CLM": "law_presidential_republic",
    "ECU": "law_presidential_republic",
    "EZO": "law_presidential_republic",
    "FRM": "law_presidential_republic",
    "HAI": "law_presidential_republic",
    "HAM": "law_presidential_republic",
    "ION": "law_presidential_republic",
    "IQU": "law_presidential_republic",
    "KAU": "law_parliamentary_republic",
    "KRA": "law_presidential_republic",
    "LAN": "law_presidential_republic",
    "LIB": "law_presidential_republic",
    "LUB": "law_presidential_republic",
    "MEX": "law_presidential_republic",
    "NPU": "law_presidential_republic",
    "ORA": "law_presidential_republic",
    "ORG": "law_presidential_republic",
    "PNI": "law_presidential_republic",
    "PRA": "law_presidential_republic",
    "PRG": "law_presidential_republic",
    "SEQ": "law_presidential_republic",
    "SPU": "law_presidential_republic",
    "SWI": "law_parliamentary_republic",
    "TEX": "law_presidential_republic",
    "TRN": "law_presidential_republic",
    "UCA": "law_presidential_republic",
    "URU": "law_presidential_republic",
    "USA": "law_presidential_republic",
    "VNZ": "law_presidential_republic",
}

# Singles' slavery law: their tag's vanilla 1836 slavery law when vanilla sets one (about 250 tags,
# from slave trade to banned), else their law set's. SLAVERY_OVERRIDES wins over both
# (tag -> law_slave_trade / law_legacy_slavery / law_debt_slavery / law_slavery_banned).
SINGLE_SLAVERY_FROM_VANILLA = True
SLAVERY_OVERRIDES = {
}

KINDS = {
    "recognised": {
        "technologies": [
            # era_1
            "academia",
            "admiralty",
            "army_reserves",
            "artillery",
            "banking",
            "centralization",
            "colonization",
            "cotton_gin",
            "currency_standards",
            "democracy",
            "distillation",
            "drydocks",
            "empiricism",
            "enclosure",
            "gunsmithing",
            "international_relations",
            "international_trade",
            "lathe",
            "law_enforcement",
            "line_infantry",
            "mandatory_service",
            "manufacturies",
            "mass_communication",
            "medical_degrees",
            "military_drill",
            "napoleonic_warfare",
            "navigation",
            "paddle_steamer",
            "prospecting",
            "rationalism",
            "romanticism",
            "sericulture",
            "shaft_mining",
            "standing_army",
            "steelworking",
            "stock_exchange",
            "tech_bureaucracy",
            "urban_planning",
            "urbanization",
            # era_2
            "atmospheric_engine",
            "central_archives",
            "central_banking",
            "corporate_charters",
            "dialectics",
            "egalitarianism",
            "general_staff",
            "intensive_agriculture",
            "joint_stock_companies",
            "labor_movement",
            "mechanical_tools",
            "percussion_cap",
            "power_of_the_purse",
            "railways",
            "screw_frigate",
        ],
        "effects": [],
        "tax_level": "medium",
    },
    "unrecognised": {
        "technologies": [
            # era_1
            "academia",
            "admiralty",
            "artillery",
            "centralization",
            "colonization",
            "democracy",
            "distillation",
            "drydocks",
            "enclosure",
            "gunsmithing",
            "international_relations",
            "international_trade",
            "law_enforcement",
            "manufacturies",
            "military_drill",
            "navigation",
            "prospecting",
            "rationalism",
            "sericulture",
            "shaft_mining",
            "standing_army",
            "steelworking",
            "tech_bureaucracy",
            "urban_planning",
            "urbanization",
        ],
        "effects": [],
        "tax_level": "low",
    },
    "decentralised": {
        # African decentralised nations mostly start with no technology (vanilla tier 7);
        # about a third start with tier 6: enclosure, standing_army, urbanization.
        "technologies": [
        ],
        "laws": [
            "law_peasant_levies",                # army_model
            "law_hereditary_bureaucrats",        # bureaucracy
            "law_state_religion",                # church_and_state
            "law_subjecthood",                   # citizenship
            "law_autocracy",                     # distribution_of_power
            "law_traditionalism",                # economic_system
            "law_right_of_assembly",             # free_speech
            "law_chiefdom",                      # governance_principles
            "law_no_workers_rights",             # labor_rights
            "law_guild_system",                  # labour_associations
            "law_serfdom",                       # land_reform
            "law_closed_borders",                # migration
            "law_debt_slavery",                  # slavery
            "law_consumption_based_taxation",    # taxation
            "law_isolationism",                  # trade_policy
        ],
        "effects": ["effect_native_conscription_3"],
        "tax_level": None,
    },
}

# ---------------------------------------------------------------- the spawn panel
# The panel opened by the button under the Ledger lists these; clicking a row places it. Tabs:
# Recognised and Unrecognised (POTENTIAL_NATIONS, by kind) and Singles (SINGLES).
# One entry per variant, so a tag can be listed more than once (1836 Russia and the USSR). A row is
# greyed out while its tag exists.
#   "id":        unique key (letters, digits and _). A placed potential nation gets the variable
#                dw_nation_<id in lower case> (e.g. dw_nation_azb_commune), to tell entries apart
#   "tag":       a vanilla tag
#   "flag":      optional: the vanilla coat of arms drawn as its flag (common/coat_of_arms, e.g.
#                "GER_monarchy"); by default the tag's untriggered flag_definitions entry. Flags are
#                drawn by _tools/render_flags.py: rerun it, then the generator, after changing these.
#   "name":      the name shown in the list
#   "subtitle":  (POTENTIAL_NATIONS) any text shown under the name, and as the heading in its
#                tooltip (e.g. "Meiji Restoration, 1868"). Singles show their capital state instead.
#   "description": (POTENTIAL_NATIONS) a few sentences on its context, shown under that heading in
#                its tooltip (singles' tooltips have no heading or description)
#   "rank":      (POTENTIAL_NATIONS) optional: the rank shown in its tooltip, a common/country_ranks key;
#                by default estimated from the 1836 population of its land
#   "kind":      "recognised" or "unrecognised": its tab (potential nations), colonisation speed,
#                and technology unless it gives "technologies". Singles take vanilla's by default.
#   "laws", "tax_level": (POTENTIAL_NATIONS) its own laws and tax level, for its situation
#   "technologies": (POTENTIAL_NATIONS) optional: its own technologies instead of its kind's list
#                Singles take their kind's technology and SINGLE_LAWS, adjusted by SINGLE_REPUBLICS
#                and the slavery rules.
#   "territory": (POTENTIAL_NATIONS) the land it gets, whoever holds it. Any of:
#       "vanilla_1836": tag      the provinces that vanilla tag held in 1836
#       "releasable":   tag      the land vanilla releases or forms that tag with (country_creation,
#                                then country_formation, then its cultures' homelands)
#       "states":   [...]        whole state regions
#       "provinces": [...]       single provinces ("x1A2B3C")
#       "sections": {state: culture}   that culture's section of a split state (state_splits.py),
#                                or {state: [culture, ...]} for several sections
#       "exclude_states": [...], "exclude_provinces": [...]
#                Singles get one province instead: their own 1836 province in their capital state,
#                city hub first (or "province": "x1A2B3C").
#   "variables": optional country variables set when placed, e.g. ["ROM_united_principality"],
#                which vanilla's dynamic names and flags of WAL test for "United Principalities"
#   "overlord":  optional tag: the row is only usable while that tag exists, and the nation becomes
#                its subject when placed ("subject_type", default "protectorate")
#   A potential nation always gets the technology its laws need (and every prerequisite), and its
#   kind's country type (so e.g. a recognised AZB is not named Shirvan).
#   "capital_state": optional; defaults to the tag's vanilla capital if that is in its territory,
#                otherwise its state with the most provinces. It spawns on that state's city hub
#                (or its first hub or province in its territory).
#   "capital_province": optional, a province of its capital state to spawn on instead (Venice, not Verona)
# It gets its kind's technology, these laws, Frontier Colonisation, the Frontier Charter, an admin
# building (if its kind has Bureaucracy) and claims on its capital and homelands.
POTENTIAL_NATIONS = [
    # ---- recognised
    {"id": "GER_RELEASE", "tag": "GER", "name": "Germany", "subtitle": "Frankfurt National Assembly, 1848",
     "description": "The dream of the Frankfurt Parliament: one German nation from the North Sea to the Alps, Austria's Germans included, under liberal law and the black, red and gold.",
     "kind": "recognised", "territory": {"releasable": "GER"},
     "laws": [
         "law_peasant_levies",                # army_model
         "law_appointed_bureaucrats",         # bureaucracy
         "law_state_religion",                # church_and_state
         "law_national_supremacy",            # citizenship
         "law_oligarchy",                     # distribution_of_power
         "law_agrarianism",                   # economic_system
         "law_religious_schools",             # education_system
         "law_censorship",                    # free_speech
         "law_monarchy",                      # governance_principles
         "law_national_guard",                # internal_security
         "law_guild_system",                  # labour_associations
         "law_tenant_farmers",                # land_reform
         "law_migration_controls",            # migration
         "law_local_police",                  # policing
         "law_slavery_banned",                # slavery
         "law_land_based_taxation",           # taxation
         "law_protectionism",                 # trade_policy
     ]},
    {"id": "WAL_1859", "tag": "WAL", "name": "United Principalities", "subtitle": "Union of Moldavia and Wallachia, 1859",
     "description": "Moldavia and Wallachia both elect Alexandru Ioan Cuza as prince, uniting the Danubian principalities in all but name under Ottoman suzerainty: the birth of Romania.",
     "flag": "ROM_united_principalities", "variables": ["ROM_united_principality"],
     "kind": "recognised", "territory": {"states": ["STATE_WALLACHIA", "STATE_MOLDAVIA"]},
     "laws": [
         "law_peasant_levies",                # army_model
         "law_appointed_bureaucrats",         # bureaucracy
         "law_state_religion",                # church_and_state
         "law_national_supremacy",            # citizenship
         "law_oligarchy",                     # distribution_of_power
         "law_agrarianism",                   # economic_system
         "law_religious_schools",             # education_system
         "law_censorship",                    # free_speech
         "law_monarchy",                      # governance_principles
         "law_national_guard",                # internal_security
         "law_guild_system",                  # labour_associations
         "law_tenant_farmers",                # land_reform
         "law_migration_controls",            # migration
         "law_local_police",                  # policing
         "law_slavery_banned",                # slavery
         "law_land_based_taxation",           # taxation
         "law_protectionism",                 # trade_policy
     ]},
    {"id": "AZB_COMMUNE", "tag": "AZB", "name": "Baku Commune", "subtitle": "Baku Soviet, 1918",
     "flag": "AZB_communist",
     "description": "Bolsheviks and Left SRs took Baku in the spring of 1918 and ruled the oil city and its governorate as a soviet commune, nationalising the oil fields before the Turkish advance broke them that summer.",
     "kind": "recognised", "territory": {"states": ["STATE_AZERBAIJAN"]},
     "laws": [
         "law_revolutionary_guard",           # army_model
         "law_communal_administration",       # bureaucracy
         "law_total_separation",              # church_and_state
         "law_multicultural",                 # citizenship
         "law_labour_suffrage",               # distribution_of_power
         "law_council_republic",              # governance_principles
         "law_cooperative_ownership",         # economic_system
         "law_public_schools",                # education_system
         "law_charitable_health_system",      # health_system
         "law_extraordinary_commission",      # internal_security
         "law_professional_navy",             # navy_model
         "law_peasant_proprietorship",        # land_reform
         "law_dedicated_police",              # policing
         "law_graduated_taxation",            # taxation
         "law_protectionism",                 # trade_policy
         "law_restricted_child_labor",        # childrens_rights
         "law_censorship",                    # free_speech
         "law_worker_protections",            # labor_rights
         "law_factory_councils",              # labour_associations
         "law_migration_controls",            # migration
         "law_women_in_the_workplace",        # rights_of_women
         "law_slavery_banned",                # slavery
         "law_wage_subsidies",                # welfare
     ]},
    {"id": "AZB_CENTROCASPIAN", "tag": "AZB", "name": "Centrocaspian Dictatorship", "subtitle": "British-backed Baku, 1918",
     "flag": "AZB_dictatorship", "overlord": "GBR", "subject_type": "protectorate",
     "description": "When the Commune fell in August 1918, the sailors of the Caspian fleet and the anti-Bolshevik parties ruled Baku as a dictatorship under British protection, until the Ottoman Army of Islam took the city in September.",
     "kind": "recognised", "territory": {"provinces": ["x6EB08E", "x0E8C3E"]},
     "laws": [
         "law_professional_army",             # army_model
         "law_appointed_bureaucrats",         # bureaucracy
         "law_freedom_of_conscience",         # church_and_state
         "law_national_supremacy",            # citizenship
         "law_autocracy",                     # distribution_of_power
         "law_interventionism",               # economic_system
         "law_public_schools",                # education_system
         "law_charitable_health_system",      # health_system
         "law_secret_police",                 # internal_security
         "law_professional_navy",             # navy_model
         "law_tenant_farmers",                # land_reform
         "law_dedicated_police",              # policing
         "law_per_capita_based_taxation",     # taxation
         "law_free_trade",                    # trade_policy
         "law_censorship",                    # free_speech
         "law_regulatory_bodies",             # labor_rights
         "law_anti_strike_laws",              # labour_associations
         "law_migration_controls",            # migration
         "law_women_own_property",            # rights_of_women
         "law_slavery_banned",                # slavery
         "law_poor_laws",                     # welfare
         "law_presidential_republic",         # governance_principles
     ]},
    {"id": "AZB_ADR", "tag": "AZB", "name": "Azerbaijan", "subtitle": "Azerbaijan Democratic Republic, 1918",
     "flag": "AZB",
     "description": "The first parliamentary republic of the Muslim world, declared at Ganja in May 1918 with votes for women, it held Baku, Ganja, Karabakh and Nakhchivan until the Red Army ended it in 1920.",
     "kind": "recognised", "territory": {"states": ["STATE_AZERBAIJAN", "STATE_ELIZAVETPOL"], "sections": {"STATE_ARMENIA": "azerbaijani"}},
     "laws": [
         "law_national_militia",              # army_model
         "law_elected_bureaucrats",           # bureaucracy
         "law_total_separation",              # church_and_state
         "law_multicultural",                 # citizenship
         "law_universal_suffrage",            # distribution_of_power
         "law_interventionism",               # economic_system
         "law_public_schools",                # education_system
         "law_charitable_health_system",      # health_system
         "law_national_guard",                # internal_security
         "law_diplomatic_navy",               # navy_model
         "law_peasant_proprietorship",        # land_reform
         "law_dedicated_police",              # policing
         "law_proportional_taxation",         # taxation
         "law_protectionism",                 # trade_policy
         "law_restricted_child_labor",        # childrens_rights
         "law_protected_speech",              # free_speech
         "law_regulatory_bodies",             # labor_rights
         "law_right_to_associate",            # labour_associations
         "law_migration_controls",            # migration
         "law_womens_suffrage",               # rights_of_women
         "law_slavery_banned",                # slavery
         "law_poor_laws",                     # welfare
         "law_parliamentary_republic",        # governance_principles
     ]},
    {"id": "RHN_1806", "tag": "RHN", "name": "Confederation of the Rhine", "subtitle": "Rheinbund, 1806",
     "description": "Napoleon's league of German princes, founded in 1806 under his protection, ended the Holy Roman Empire. At its height it bound every German state outside Austria, Prussia and Holstein to France, from Westphalia and Saxony to a Bavaria that held the Tyrol, while France annexed the left bank of the Rhine.",
     "flag": "RHN", "overlord": "FRA", "subject_type": "puppet",
     "kind": "recognised",
     "territory": {"states": ["STATE_HESSE", "STATE_SAXONY", "STATE_ANHALT", "STATE_FRANCONIA", "STATE_BAVARIA",
                              "STATE_BRUNSWICK", "STATE_HANNOVER", "STATE_BADEN", "STATE_WURTTEMBERG", "STATE_RUHR",
                              "STATE_WESTPHALIA", "STATE_ELBE", "STATE_MECKLENBURG", "STATE_TYROL", "STATE_SOUTH_TYROL"]},
     "laws": [
         "law_mass_conscription",             # army_model
         "law_appointed_bureaucrats",         # bureaucracy
         "law_freedom_of_conscience",         # church_and_state
         "law_national_supremacy",            # citizenship
         "law_autocracy",                     # distribution_of_power
         "law_agrarianism",                   # economic_system
         "law_religious_schools",             # education_system
         "law_censorship",                    # free_speech
         "law_monarchy",                      # governance_principles
         "law_secret_police",                 # internal_security
         "law_guild_system",                  # labour_associations
         "law_tenant_farmers",                # land_reform
         "law_migration_controls",            # migration
         "law_dedicated_police",              # policing
         "law_slavery_banned",                # slavery
         "law_land_based_taxation",           # taxation
         "law_protectionism",                 # trade_policy
     ]},
    {"id": "CAU_1918", "tag": "CAU", "name": "Transcaucasia", "subtitle": "Transcaucasian Democratic Federative Republic, 1918",
     "description": "When Russia left the war, the Seim at Tiflis declared Georgia, Armenia and Azerbaijan one federal republic in April 1918, led by Georgian Mensheviks. It claimed all of Russian Transcaucasia, Baku and Kars included, but the Ottoman advance broke it into its three nations after barely a month.",
     "flag": "CAU",
     "kind": "recognised", "territory": {"releasable": "CAU"},
     "laws": [
         "law_national_militia",              # army_model
         "law_appointed_bureaucrats",         # bureaucracy
         "law_total_separation",              # church_and_state
         "law_multicultural",                 # citizenship
         "law_universal_suffrage",            # distribution_of_power
         "law_interventionism",               # economic_system
         "law_public_schools",                # education_system
         "law_charitable_health_system",      # health_system
         "law_national_guard",                # internal_security
         "law_peasant_proprietorship",        # land_reform
         "law_dedicated_police",              # policing
         "law_proportional_taxation",         # taxation
         "law_protectionism",                 # trade_policy
         "law_restricted_child_labor",        # childrens_rights
         "law_protected_speech",              # free_speech
         "law_regulatory_bodies",             # labor_rights
         "law_right_to_associate",            # labour_associations
         "law_migration_controls",            # migration
         "law_womens_suffrage",               # rights_of_women
         "law_slavery_banned",                # slavery
         "law_poor_laws",                     # welfare
         "law_parliamentary_republic",        # governance_principles
     ]},
    {"id": "AFS_CONGO", "tag": "AFS", "name": "Congo Free State", "subtitle": "Leopold II's Free State, 1885",
     "description": "The Berlin Conference recognised the Congo basin as the personal domain of Leopold II of the Belgians, a free-trade state in name. His Force Publique and the concession companies wrung rubber and ivory from its people by forced labour and mutilation, until an international outcry made Belgium annex it in 1908.",
     "flag": "AFS", "kind": "recognised", "capital_state": "STATE_BAS_CONGO",
     "overlord": "BEL", "subject_type": "personal_union",     # Leopold was king of both, as in vanilla's event
     "territory": {"states": ["STATE_BAS_CONGO", "STATE_KASAI", "STATE_EQUATEUR", "STATE_CONGO_ORIENTALE", "STATE_KATANGA"]},
     "laws": [
         "law_professional_army",             # army_model
         "law_appointed_bureaucrats",         # bureaucracy
         "law_freedom_of_conscience",         # church_and_state
         "law_racial_segregation",            # citizenship
         "law_autocracy",                     # distribution_of_power
         "law_interventionism",               # economic_system
         "law_religious_schools",             # education_system
         "law_outlawed_dissent",              # free_speech
         "law_monarchy",                      # governance_principles
         "law_no_home_affairs",               # internal_security
         "law_no_workers_rights",             # labor_rights
         "law_serfdom",                       # land_reform
         "law_migration_controls",            # migration
         "law_local_police",                  # policing
         "law_no_womens_rights",              # rights_of_women
         "law_debt_slavery",                  # slavery
         "law_per_capita_based_taxation",     # taxation
         "law_free_trade",                    # trade_policy
     ]},
    {"id": "BIC_RAJ", "tag": "BIC", "name": "British Raj", "subtitle": "Indian Empire, 1858",
     "description": "After the Rebellion of 1857 the Crown took India from the Company and ruled it through a Viceroy, directly or through the princely states. At its height it stretched from Baluchistan and the Khyber to Upper Burma, annexed in 1886.",
     "flag": "BIC", "overlord": "GBR", "subject_type": "colony",
     "kind": "recognised",
     "territory": {"states": ["STATE_GUJARAT", "STATE_SINDH", "STATE_CENTRAL_PROVINCES", "STATE_AWADH", "STATE_MALWA",
                              "STATE_AGRA", "STATE_BUNDELKHAND", "STATE_BIHAR", "STATE_EAST_BENGAL", "STATE_WEST_BENGAL",
                              "STATE_ASSAM", "STATE_ORISSA", "STATE_PUNJAB", "STATE_HILL_PUNJAB", "STATE_DELHI",
                              "STATE_RAJPUTANA", "STATE_CIRCARS", "STATE_MYSORE", "STATE_TRAVANCORE", "STATE_MADRAS",
                              "STATE_HYDERABAD", "STATE_KURNOOL", "STATE_BOMBAY", "STATE_KASHMIR", "STATE_PASHTUNISTAN",
                              "STATE_BALUCHISTAN", "STATE_QUETTA", "STATE_ARAKAN", "STATE_PEGU", "STATE_MANDALAY",
                              "STATE_KACHIN", "STATE_SHAN_STATES"],
                   "sections": {"STATE_TENASSERIM": ["mon", "karen", "burmese"]}},
     "laws": [
         "law_professional_army",             # army_model
         "law_appointed_bureaucrats",         # bureaucracy
         "law_freedom_of_conscience",         # church_and_state
         "law_racial_segregation",            # citizenship
         "law_autocracy",                     # distribution_of_power
         "law_laissez_faire",                 # economic_system
         "law_religious_schools",             # education_system
         "law_censorship",                    # free_speech
         "law_colonial_administration",       # governance_principles
         "law_national_guard",                # internal_security
         "law_tenant_farmers",                # land_reform
         "law_no_migration_controls",         # migration
         "law_dedicated_police",              # policing
         "law_slavery_banned",                # slavery
         "law_land_based_taxation",           # taxation
         "law_free_trade",                    # trade_policy
     ]},
    {"id": "BIC_EIC", "tag": "BIC", "name": "East India Company", "subtitle": "Company rule, 1857",
     "description": "A trading company with its own army and civil service, the Honourable East India Company ruled most of the subcontinent for the Crown by 1857, directly or through allied princes, from Sindh and the Punjab to Lower Burma. The Rebellion of that year ended its rule.",
     "flag": "BIC", "overlord": "GBR", "subject_type": "chartered_company",
     "kind": "recognised",
     "territory": {"states": ["STATE_GUJARAT", "STATE_SINDH", "STATE_CENTRAL_PROVINCES", "STATE_AWADH", "STATE_MALWA",
                              "STATE_AGRA", "STATE_BUNDELKHAND", "STATE_BIHAR", "STATE_EAST_BENGAL", "STATE_WEST_BENGAL",
                              "STATE_ASSAM", "STATE_ORISSA", "STATE_PUNJAB", "STATE_HILL_PUNJAB", "STATE_DELHI",
                              "STATE_RAJPUTANA", "STATE_CIRCARS", "STATE_MYSORE", "STATE_TRAVANCORE", "STATE_MADRAS",
                              "STATE_HYDERABAD", "STATE_KURNOOL", "STATE_BOMBAY", "STATE_KASHMIR", "STATE_PASHTUNISTAN",
                              "STATE_ARAKAN", "STATE_PEGU"],
                   "sections": {"STATE_TENASSERIM": ["mon", "karen", "burmese"]}},
     "laws": [
         "law_professional_army",             # army_model
         "law_appointed_bureaucrats",         # bureaucracy
         "law_freedom_of_conscience",         # church_and_state
         "law_racial_segregation",            # citizenship
         "law_autocracy",                     # distribution_of_power
         "law_interventionism",               # economic_system
         "law_religious_schools",             # education_system
         "law_censorship",                    # free_speech
         "law_colonial_administration",       # governance_principles
         "law_national_guard",                # internal_security
         "law_tenant_farmers",                # land_reform
         "law_migration_controls",            # migration
         "law_local_police",                  # policing
         "law_slavery_banned",                # slavery
         "law_land_based_taxation",           # taxation
         "law_mercantilism",                  # trade_policy
     ]},
    {"id": "BIC_BENGAL", "tag": "BIC", "name": "Bengal Free State", "subtitle": "Independent British Bengal",
     "description": "If Indian nationalists ever broke Company rule, the British of Calcutta might hold on to Bengal alone: an independent free state of merchants and planters over Bengal, Bihar, Assam and Arakan, cut loose from London.",
     "flag": "BIC", "variables": ["bengal_free_state"],
     "kind": "recognised",
     "territory": {"states": ["STATE_WEST_BENGAL", "STATE_EAST_BENGAL", "STATE_BIHAR", "STATE_ASSAM", "STATE_ARAKAN"]},
     "laws": [
         "law_professional_army",             # army_model
         "law_appointed_bureaucrats",         # bureaucracy
         "law_freedom_of_conscience",         # church_and_state
         "law_racial_segregation",            # citizenship
         "law_wealth_voting",                 # distribution_of_power
         "law_laissez_faire",                 # economic_system
         "law_religious_schools",             # education_system
         "law_censorship",                    # free_speech
         "law_parliamentary_republic",        # governance_principles
         "law_national_guard",                # internal_security
         "law_tenant_farmers",                # land_reform
         "law_migration_controls",            # migration
         "law_dedicated_police",              # policing
         "law_slavery_banned",                # slavery
         "law_land_based_taxation",           # taxation
         "law_free_trade",                    # trade_policy
     ]},
    {"id": "BNT_VOIVODESHIP", "tag": "BNT", "name": "Serbian Voivodship", "subtitle": "Voivodeship of Serbia and Banat of Temeschwar, 1849",
     "description": "Proclaimed by the Serbs of southern Hungary in the revolution of 1848, the Voivodeship was made an Austrian crown land in 1849, ruled from Temeschwar over the Banat, the Batschka and Srem, until Vienna gave it back to Hungary in 1860.",
     "flag": "BNT", "variables": ["serbian_voivoideship_var"], "overlord": "AUS", "subject_type": "crown_land",
     "kind": "recognised", "capital_state": "STATE_BANAT",
     "territory": {"states": ["STATE_BANAT", "STATE_DELVIDEK"], "sections": {"STATE_SLAVONIA": "serb"}},
     "laws": [
         "law_professional_army",             # army_model
         "law_appointed_bureaucrats",         # bureaucracy
         "law_state_religion",                # church_and_state
         "law_cultural_exclusion",            # citizenship
         "law_autocracy",                     # distribution_of_power
         "law_interventionism",               # economic_system
         "law_religious_schools",             # education_system
         "law_censorship",                    # free_speech
         "law_monarchy",                      # governance_principles
         "law_national_guard",                # internal_security
         "law_tenant_farmers",                # land_reform
         "law_migration_controls",            # migration
         "law_dedicated_police",              # policing
         "law_slavery_banned",                # slavery
         "law_land_based_taxation",           # taxation
         "law_protectionism",                 # trade_policy
     ]},
    {"id": "CAM_KHMER", "tag": "CAM", "name": "Khmer Empire", "subtitle": "Angkor, c. 1200",
     "description": "From Angkor the god-kings of the Khmer ruled the Mekong and the Chao Phraya, building the greatest temples of Southeast Asia. Under Jayavarman VII, around 1200, the empire reached from the Mekong delta across the Khorat plateau and Laos to the plains of central Siam.",
     "flag": "CAM", "kind": "recognised",
     "territory": {"states": ["STATE_CAMBODIA", "STATE_MEKONG", "STATE_NAKHON_RATCHASIMA", "STATE_BANGKOK", "STATE_LAOS"]},
     "laws": [
         "law_peasant_levies",                # army_model
         "law_hereditary_bureaucrats",        # bureaucracy
         "law_state_religion",                # church_and_state
         "law_subjecthood",                   # citizenship
         "law_autocracy",                     # distribution_of_power
         "law_traditionalism",                # economic_system
         "law_religious_schools",             # education_system
         "law_censorship",                    # free_speech
         "law_monarchy",                      # governance_principles
         "law_no_home_affairs",               # internal_security
         "law_serfdom",                       # land_reform
         "law_migration_controls",            # migration
         "law_local_police",                  # policing
         "law_no_womens_rights",              # rights_of_women
         "law_legacy_slavery",                # slavery
         "law_land_based_taxation",           # taxation
         "law_mercantilism",                  # trade_policy
     ]},
    {"id": "SIC_REPUBLIC", "tag": "SIC", "name": "Sicily", "subtitle": "Sicilian Revolution, 1848",
     "description": "Palermo rose against the Bourbons in January 1848, the first of that year's revolutions. The island restored its own parliament and national guard and declared the Bourbon king deposed, until Neapolitan troops retook it in 1849.",
     "flag": "SIC_republic", "kind": "recognised",
     "territory": {"states": ["STATE_SICILY"]},
     "laws": [
         "law_national_militia",              # army_model
         "law_appointed_bureaucrats",         # bureaucracy
         "law_state_religion",                # church_and_state
         "law_national_supremacy",            # citizenship
         "law_landed_voting",                 # distribution_of_power
         "law_agrarianism",                   # economic_system
         "law_religious_schools",             # education_system
         "law_right_of_assembly",             # free_speech
         "law_parliamentary_republic",        # governance_principles
         "law_national_guard",                # internal_security
         "law_latifundias",                   # land_reform
         "law_migration_controls",            # migration
         "law_local_police",                  # policing
         "law_slavery_banned",                # slavery
         "law_land_based_taxation",           # taxation
         "law_protectionism",                 # trade_policy
     ]},
    {"id": "SIC_TWO_SICILIES", "tag": "SIC", "name": "Two Sicilies", "subtitle": "Kingdom of the Two Sicilies, 1816",
     "description": "The Bourbons of Naples joined their two crowns in 1816, ruling all of southern Italy and Sicily from Naples, the largest city in Italy. Reactionary and wary of reform, the kingdom fell to Garibaldi's Thousand in 1860.",
     "flag": "SIC", "kind": "recognised",
     "territory": {"states": ["STATE_SICILY", "STATE_CAMPANIA", "STATE_ABRUZZO", "STATE_CALABRIA", "STATE_APULIA"]},
     "laws": [                                # vanilla's 1836 Two Sicilies (reactionary politics)
         "law_professional_army",             # army_model
         "law_hereditary_bureaucrats",        # bureaucracy
         "law_state_religion",                # church_and_state
         "law_subjecthood",                   # citizenship
         "law_autocracy",                     # distribution_of_power
         "law_traditionalism",                # economic_system
         "law_censorship",                    # free_speech
         "law_monarchy",                      # governance_principles
         "law_no_workers_rights",             # labor_rights
         "law_guild_system",                  # labour_associations
         "law_latifundias",                   # land_reform
         "law_migration_controls",            # migration
         "law_local_police",                  # policing
         "law_land_based_taxation",           # taxation
         "law_mercantilism",                  # trade_policy
     ]},
    {"id": "VEN_REPUBLIC", "tag": "VEN", "name": "Most Serene Republic of Venice", "subtitle": "Serenissima, c. 1500",
     "description": "Ruled by its Doge, Great Council and the feared Council of Ten, Venice was the great sea power of the Mediterranean. Around 1500 it held the Terraferma from Friuli to Bergamo and Brescia, and a Stato da Mar of Istria, Dalmatia, the Ionian Islands, Crete and Cyprus.",
     "flag": "VEN", "kind": "recognised", "capital_province": "xB001A0",
     "territory": {"states": ["STATE_VENETIA", "STATE_DALMATIA", "STATE_IONIAN_ISLANDS", "STATE_CRETE", "STATE_CYPRUS"],
                   "provinces": ["x867A90", "x4713EE", "x9AC196"],     # Brescia, Bergamo, Valcamonica
                   "sections": {"STATE_ISTRIA": "north_italian"}},
     "laws": [
         "law_professional_army",             # army_model
         "law_appointed_bureaucrats",         # bureaucracy
         "law_state_religion",                # church_and_state
         "law_cultural_exclusion",            # citizenship
         "law_oligarchy",                     # distribution_of_power
         "law_interventionism",               # economic_system
         "law_religious_schools",             # education_system
         "law_censorship",                    # free_speech
         "law_parliamentary_republic",        # governance_principles
         "law_secret_police",                 # internal_security
         "law_professional_navy",             # navy_model
         "law_tenant_farmers",                # land_reform
         "law_migration_controls",            # migration
         "law_local_police",                  # policing
         "law_slavery_banned",                # slavery
         "law_land_based_taxation",           # taxation
         "law_mercantilism",                  # trade_policy
     ]},
    {"id": "HBC_COMPANY", "tag": "HBC", "name": "Hudson’s Bay Company", "subtitle": "Rupert's Land and the Columbia District, 1821",
     "description": "Chartered in 1670 over every river draining into Hudson Bay, the Company absorbed its rival North West Company in 1821 and ran the fur trade from Labrador to the Pacific, Oregon included, under the British crown, until it sold Rupert's Land to Canada in 1870.",
     "flag": "HBC", "overlord": "GBR", "subject_type": "chartered_company",
     "kind": "recognised",
     "territory": {"vanilla_1836": "HBC", "states": ["STATE_WASHINGTON", "STATE_OREGON", "STATE_IDAHO"]},
     "laws": [
         "law_national_militia",              # army_model
         "law_appointed_bureaucrats",         # bureaucracy
         "law_freedom_of_conscience",         # church_and_state
         "law_cultural_exclusion",            # citizenship
         "law_oligarchy",                     # distribution_of_power
         "law_interventionism",               # economic_system
         "law_religious_schools",             # education_system
         "law_censorship",                    # free_speech
         "law_colonial_administration",       # governance_principles
         "law_no_home_affairs",               # internal_security
         "law_tenant_farmers",                # land_reform
         "law_migration_controls",            # migration
         "law_local_police",                  # policing
         "law_slavery_banned",                # slavery
         "law_per_capita_based_taxation",     # taxation
         "law_mercantilism",                  # trade_policy
     ]},
    # ---- unrecognised
    {"id": "AZB_SHIRVAN", "tag": "AZB", "name": "Shirvan", "subtitle": "Realm of the Shirvanshahs",
     "flag": "AZB_shirvan",
     "description": "For a thousand years the Shirvanshahs ruled the land between the Kura and the Caucasus from Shamakhi and Baku, a crossroads of the silk and oil trades of the Caspian.",
     "kind": "unrecognised", "territory": {"states": ["STATE_AZERBAIJAN"]},
     "laws": [
         "law_peasant_levies",                # army_model
         "law_hereditary_bureaucrats",        # bureaucracy
         "law_state_religion",                # church_and_state
         "law_subjecthood",                   # citizenship
         "law_autocracy",                     # distribution_of_power
         "law_traditionalism",                # economic_system
         "law_no_schools",                    # education_system
         "law_no_home_affairs",               # internal_security
         "law_serfdom",                       # land_reform
         "law_local_police",                  # policing
         "law_land_based_taxation",           # taxation
         "law_mercantilism",                  # trade_policy
         "law_censorship",                    # free_speech
         "law_migration_controls",            # migration
         "law_no_womens_rights",              # rights_of_women
         "law_debt_slavery",                  # slavery
         "law_monarchy",                      # governance_principles
     ]},
    {"id": "MSH_ROZVI", "tag": "MSH", "name": "Rozvi", "subtitle": "Changamire Empire, c. 1700",
     "description": "The Changamire dynasty drove the Portuguese from the gold fields of the Zimbabwe plateau in the 1690s and built the Rozvi Empire, the greatest Shona state since Great Zimbabwe.",
     "kind": "unrecognised", "territory": {"states": ["STATE_ZAMBEZI"]},
     "laws": [
         "law_warrior_caste",                 # army_model
         "law_hereditary_bureaucrats",        # bureaucracy
         "law_state_religion",                # church_and_state
         "law_subjecthood",                   # citizenship
         "law_autocracy",                     # distribution_of_power
         "law_traditionalism",                # economic_system
         "law_no_schools",                    # education_system
         "law_no_home_affairs",               # internal_security
         "law_serfdom",                       # land_reform
         "law_no_police",                     # policing
         "law_land_based_taxation",           # taxation
         "law_mercantilism",                  # trade_policy
         "law_no_womens_rights",              # rights_of_women
         "law_debt_slavery",                  # slavery
         "law_chiefs_distribute_aid",         # welfare
         "law_monarchy",                      # governance_principles
     ]},
    {"id": "MSH_1836", "tag": "MSH", "name": "Mashona", "subtitle": "Shona chiefdoms, 1836",
     "description": "By 1836 the Rozvi Empire had broken up under the Nguni invasions, leaving the Shona of the plateau as a patchwork of chiefdoms, soon to face the Ndebele of Mzilikazi.",
     "kind": "unrecognised", "territory": {"vanilla_1836": "MSH"},
     "laws": [
         "law_peasant_levies",                # army_model
         "law_hereditary_bureaucrats",        # bureaucracy
         "law_state_religion",                # church_and_state
         "law_subjecthood",                   # citizenship
         "law_elder_council",                 # distribution_of_power
         "law_traditionalism",                # economic_system
         "law_no_schools",                    # education_system
         "law_no_home_affairs",               # internal_security
         "law_serfdom",                       # land_reform
         "law_no_police",                     # policing
         "law_land_based_taxation",           # taxation
         "law_isolationism",                  # trade_policy
         "law_no_womens_rights",              # rights_of_women
         "law_debt_slavery",                  # slavery
         "law_chiefs_distribute_aid",         # welfare
         "law_chiefdom",                      # governance_principles
     ]},
    {"id": "TPG_1853", "tag": "TPG", "name": "Heavenly Kingdom", "subtitle": "Taiping Heavenly Kingdom, 1853",
     "description": "Hong Xiuquan, who believed himself the younger brother of Jesus, raised the God Worshippers in Guangxi in 1851 and made Nanjing his Heavenly Capital in 1853. At its height his kingdom held the rich lower Yangtze from Jiangxi to the sea, until the Qing retook Nanjing in 1864 after the deadliest civil war of the century.",
     "flag": "TPG",
     "kind": "unrecognised",
     "territory": {"states": ["STATE_NANJING", "STATE_SUZHOU", "STATE_ZHEJIANG", "STATE_SOUTHERN_ANHUI", "STATE_JIANGXI"]},
     "laws": [
         "law_peasant_levies",                # army_model
         "law_appointed_bureaucrats",         # bureaucracy
         "law_state_religion",                # church_and_state
         "law_national_supremacy",            # citizenship
         "law_autocracy",                     # distribution_of_power
         "law_traditionalism",                # economic_system
         "law_religious_schools",             # education_system
         "law_outlawed_dissent",              # free_speech
         "law_theocracy",                     # governance_principles
         "law_no_home_affairs",               # internal_security
         "law_no_workers_rights",             # labor_rights
         "law_peasant_proprietorship",        # land_reform
         "law_no_migration_controls",         # migration
         "law_local_police",                  # policing
         "law_women_own_property",            # rights_of_women
         "law_slavery_banned",                # slavery
         "law_land_based_taxation",           # taxation
         "law_protectionism",                 # trade_policy
     ]},
    {"id": "SAK_SUMATRA", "tag": "SAK", "name": "Sumatra", "subtitle": "The island united under Siak",
     "description": "Siak Sri Indrapura, the strongest Malay sultanate of Sumatra's east coast in the 18th century, held sway over the pepper and tin trade of the Straits. Here it unites the whole island, from Aceh to Lampung, under one sultan.",
     "flag": "SAK", "kind": "unrecognised",
     "territory": {"states": ["STATE_ACEH", "STATE_NORTH_SUMATRA", "STATE_SOUTH_SUMATRA"]},
     "laws": [
         "law_peasant_levies",                # army_model
         "law_hereditary_bureaucrats",        # bureaucracy
         "law_state_religion",                # church_and_state
         "law_subjecthood",                   # citizenship
         "law_autocracy",                     # distribution_of_power
         "law_traditionalism",                # economic_system
         "law_religious_schools",             # education_system
         "law_censorship",                    # free_speech
         "law_monarchy",                      # governance_principles
         "law_no_home_affairs",               # internal_security
         "law_serfdom",                       # land_reform
         "law_migration_controls",            # migration
         "law_local_police",                  # policing
         "law_no_womens_rights",              # rights_of_women
         "law_debt_slavery",                  # slavery
         "law_land_based_taxation",           # taxation
         "law_mercantilism",                  # trade_policy
     ]},
    {"id": "KLT_KALIMANTAN", "tag": "KLT", "name": "Kalimantan", "subtitle": "The sultanates of Borneo united",
     "description": "Borneo's coast was shared by Malay sultanates, Brunei, Sambas, Pontianak, Banjar and Kutai, trading with the Dayak peoples of the forest interior. Here one sultan rules the whole island.",
     "kind": "unrecognised", "territory": {"releasable": "KLT"},
     "laws": [
         "law_peasant_levies",                # army_model
         "law_hereditary_bureaucrats",        # bureaucracy
         "law_state_religion",                # church_and_state
         "law_subjecthood",                   # citizenship
         "law_autocracy",                     # distribution_of_power
         "law_traditionalism",                # economic_system
         "law_religious_schools",             # education_system
         "law_censorship",                    # free_speech
         "law_monarchy",                      # governance_principles
         "law_no_home_affairs",               # internal_security
         "law_serfdom",                       # land_reform
         "law_migration_controls",            # migration
         "law_local_police",                  # policing
         "law_no_womens_rights",              # rights_of_women
         "law_debt_slavery",                  # slavery
         "law_land_based_taxation",           # taxation
         "law_mercantilism",                  # trade_policy
     ]},
]

# Singles: one-province nations placed to colonise the world, in the same format (no territory).
# Their kind is vanilla's (country_type: recognized or colonial -> recognised, else unrecognised);
# give "kind" to override it.
SINGLES = [
    {"id": "GBR_single", "tag": "GBR", "name": "Great Britain"},
    {"id": "USA_single", "tag": "USA", "name": "United States"},
    {"id": "NET_single", "tag": "NET", "name": "Netherlands"},
    {"id": "FRA_single", "tag": "FRA", "name": "France"},
    {"id": "RUS_single", "tag": "RUS", "name": "Russia", "capital_state": "STATE_MOSCOW"},
    {"id": "UKR_single", "tag": "UKR", "name": "Ukraine"},
    {"id": "CHI_single", "tag": "CHI", "name": "Great Qing"},
    {"id": "PER_single", "tag": "PER", "name": "Persia"},
    {"id": "MUG_single", "tag": "MUG", "name": "Hindustan"},
    {"id": "SIA_single", "tag": "SIA", "name": "Siam"},
]
