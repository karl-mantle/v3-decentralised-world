"""
The start nation, the nations it can spawn, and each class's starting technology and laws.
Edit these lists, then regenerate.

  Class 1 - recognised centralised states (technology based on vanilla Great Britain)
  Class 2 - unrecognised centralised states (technology based on vanilla Great Qing)
  Class 3 - the decentralised culture-based states made by the generator
            (based on vanilla decentralised African nations such as Hehe and Maasai)

At game start only START_NATION (Jan Mayen) and the Class 3 tags are on the map. Jan Mayen's
decisions spawn the Class 1 and 2 nations in NATIONS, each on one province of its capital state.

"technologies": every technology a class starts with researched (Class 1 and 2 nations get theirs
        when they spawn).
"laws": the law in each law group (one per group; the comment names the group). A group left out
        keeps the game's default. Class 1 and 2 laws are per nation, in NATIONS.
"effects": extra vanilla scripted effects run at start or spawn (e.g. native conscription).
"tax_level": very_low / low / medium / high / very_high, or None for the game default.
"""

# The only centralised country at game start: a control nation on one province, with just
# enough pops to function. Its decisions spawn the NATIONS below (player only; never the AI).
START_NATION = {
    "tag": "JMY",
    "name": "Jan Mayen",
    "province": "x31968A",
    "culture": "norwegian",
    "pops": 5000,
    "color": "200 215 230",
}

# Class 1 and 2 nations Jan Mayen can spawn. Each gets one province in its vanilla capital state
# ("capital_state" overrides it), its class's technology, these laws and Frontier Colonisation;
# "label" overrides the vanilla name on its spawn option.
NATIONS = {
    # ---- Class 1
    "ENG": {"class": 1, "laws": [               # vanilla Great Britain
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
    ]},
    "FRA": {"class": 1, "laws": [               # a post-revolutionary secular republic
        "law_national_militia",              # army_model
        "law_appointed_bureaucrats",         # bureaucracy
        "law_total_separation",              # church_and_state
        "law_cultural_exclusion",            # citizenship
        "law_census_voting",                 # distribution_of_power
        "law_interventionism",               # economic_system
        "law_public_schools",                # education_system
        "law_right_of_assembly",             # free_speech
        "law_presidential_republic",         # governance_principles
        "law_charitable_health_system",      # health_system
        "law_national_guard",                # internal_security
        "law_combination_acts",              # labour_associations
        "law_peasant_proprietorship",        # land_reform
        "law_migration_controls",            # migration
        "law_professional_navy",             # navy_model
        "law_dedicated_police",              # policing
        "law_women_own_property",            # rights_of_women
        "law_slavery_banned",                # slavery
        "law_per_capita_based_taxation",     # taxation
        "law_protectionism",                 # trade_policy
        "law_poor_laws",                     # welfare
    ]},
    "NET": {"class": 1, "laws": [               # a liberal trading republic
        "law_professional_army",             # army_model
        "law_elected_bureaucrats",           # bureaucracy
        "law_freedom_of_conscience",         # church_and_state
        "law_national_supremacy",            # citizenship
        "law_wealth_voting",                 # distribution_of_power
        "law_laissez_faire",                 # economic_system
        "law_private_schools",               # education_system
        "law_right_of_assembly",             # free_speech
        "law_parliamentary_republic",        # governance_principles
        "law_charitable_health_system",      # health_system
        "law_guaranteed_liberties",          # internal_security
        "law_right_to_associate",            # labour_associations
        "law_peasant_proprietorship",        # land_reform
        "law_no_migration_controls",         # migration
        "law_diplomatic_navy",               # navy_model
        "law_local_police",                  # policing
        "law_women_own_property",            # rights_of_women
        "law_slavery_banned",                # slavery
        "law_per_capita_based_taxation",     # taxation
        "law_free_trade",                    # trade_policy
        "law_poor_laws",                     # welfare
    ]},
    "RUS": {"class": 1, "capital_state": "STATE_MOSCOW", "tax_level": "low", "laws": [   # vanilla Russia: autocratic tsardom
        "law_peasant_levies",                # army_model
        "law_military_bureaucrats",          # bureaucracy
        "law_caesaropapism",                 # church_and_state
        "law_official_nationality",          # citizenship
        "law_autocracy",                     # distribution_of_power
        "law_traditionalism",                # economic_system
        "law_censorship",                    # free_speech
        "law_monarchy",                      # governance_principles
        "law_third_section",                 # internal_security
        "law_serfdom",                       # land_reform
        "law_closed_borders",                # migration
        "law_professional_navy",             # navy_model
        "law_women_own_property",            # rights_of_women
        "law_land_based_taxation",           # taxation
    ]},
    "AUS": {"class": 1, "laws": [               # an average Balkan-style monarchy, a base for releases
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
    # ---- Class 2
    "CHI": {"class": 2, "laws": [               # vanilla Great Qing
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
    "TUR": {"class": 2, "label": "Ottoman Empire", "tax_level": "medium", "laws": [   # vanilla Ottoman Empire, 1836
        "law_millet_system",                 # church_and_state
        "law_subjecthood",                   # citizenship
        "law_autocracy",                     # distribution_of_power
        "law_traditionalism",                # economic_system
        "law_censorship",                    # free_speech
        "law_monarchy",                      # governance_principles
        "law_land_based_taxation",           # taxation
        "law_slave_trade",                   # slavery
    ]},
    "PER": {"class": 2, "tax_level": "medium", "laws": [   # a somewhat liberal theocracy
        "law_professional_army",             # army_model
        "law_appointed_bureaucrats",         # bureaucracy
        "law_people_of_the_book",            # church_and_state
        "law_subjecthood",                   # citizenship
        "law_oligarchy",                     # distribution_of_power
        "law_traditionalism",                # economic_system
        "law_religious_schools",             # education_system
        "law_right_of_assembly",             # free_speech
        "law_theocracy",                     # governance_principles
        "law_tenant_farmers",                # land_reform
        "law_migration_controls",            # migration
        "law_legacy_slavery",                # slavery
        "law_land_based_taxation",           # taxation
        "law_mercantilism",                  # trade_policy
    ]},
    "NEJ": {"class": 2, "laws": [               # an oppressive theocracy
        "law_peasant_levies",                # army_model
        "law_hereditary_bureaucrats",        # bureaucracy
        "law_state_religion",                # church_and_state
        "law_subjecthood",                   # citizenship
        "law_autocracy",                     # distribution_of_power
        "law_traditionalism",                # economic_system
        "law_no_schools",                    # education_system
        "law_censorship",                    # free_speech
        "law_theocracy",                     # governance_principles
        "law_national_guard",                # internal_security
        "law_serfdom",                       # land_reform
        "law_closed_borders",                # migration
        "law_no_womens_rights",              # rights_of_women
        "law_slave_trade",                   # slavery
        "law_land_based_taxation",           # taxation
        "law_isolationism",                  # trade_policy
    ]},
    "KON": {"class": 2, "laws": [               # an oppressive slaving kingdom
        "law_peasant_levies",                # army_model
        "law_hereditary_bureaucrats",        # bureaucracy
        "law_state_religion",                # church_and_state
        "law_subjecthood",                   # citizenship
        "law_autocracy",                     # distribution_of_power
        "law_traditionalism",                # economic_system
        "law_no_schools",                    # education_system
        "law_censorship",                    # free_speech
        "law_monarchy",                      # governance_principles
        "law_national_guard",                # internal_security
        "law_serfdom",                       # land_reform
        "law_closed_borders",                # migration
        "law_slave_trade",                   # slavery
        "law_land_based_taxation",           # taxation
        "law_mercantilism",                  # trade_policy
    ]},
    "SIA": {"class": 2, "laws": [               # a less oppressive kingdom without slavery
        "law_professional_army",             # army_model
        "law_appointed_bureaucrats",         # bureaucracy
        "law_state_religion",                # church_and_state
        "law_subjecthood",                   # citizenship
        "law_oligarchy",                     # distribution_of_power
        "law_traditionalism",                # economic_system
        "law_religious_schools",             # education_system
        "law_right_of_assembly",             # free_speech
        "law_monarchy",                      # governance_principles
        "law_tenant_farmers",                # land_reform
        "law_migration_controls",            # migration
        "law_slavery_banned",                # slavery
        "law_land_based_taxation",           # taxation
        "law_mercantilism",                  # trade_policy
    ]},
}

CLASSES = {
    1: {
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
    2: {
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
    3: {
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
