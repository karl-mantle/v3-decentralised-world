"""
Starting technology and laws for each class of country. Edit these lists, then regenerate.

  Class 1 - recognised centralised states (based on vanilla Great Britain)
  Class 2 - unrecognised centralised states (based on vanilla Great Qing)
  Class 3 - the decentralised culture-based states made by the generator
            (based on vanilla decentralised African nations such as Hehe and Maasai)

"technologies": every technology the country starts with researched.
"laws": the law the country starts with in each law group (one per group; the comment
        names the group). A group left out keeps the game's default.
"effects": extra vanilla scripted effects run at start (e.g. native conscription).
"tax_level": very_low / low / medium / high / very_high, or None for the game default.
Class 1 and 2 countries are listed in CLASS_1_TAGS / CLASS_2_TAGS.
"""

CLASS_1_TAGS = ["ENG"]
CLASS_2_TAGS = ["CHI"]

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
        "laws": [
            "law_professional_army",             # army_model
            "law_appointed_bureaucrats",         # bureaucracy
            "law_freedom_of_conscience",         # church_and_state
            "law_national_supremacy",            # citizenship
            "law_frontier_colonization",         # colonization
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
        "laws": [
            "law_appointed_bureaucrats",         # bureaucracy
            "law_freedom_of_conscience",         # church_and_state
            "law_subjecthood",                   # citizenship
            "law_frontier_colonization",         # colonization
            "law_autocracy",                     # distribution_of_power
            "law_traditionalism",                # economic_system
            "law_censorship",                    # free_speech
            "law_monarchy",                      # governance_principles
            "law_serfdom",                       # land_reform
            "law_closed_borders",                # migration
            "law_land_based_taxation",           # taxation
            "law_canton_system",                 # trade_policy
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
