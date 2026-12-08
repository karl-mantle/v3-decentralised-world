"""
The starting technology and laws of the decentralised tags (DS01, DS02, ...), the only countries on
the map at game start. Based on vanilla decentralised African nations such as Hehe and Maasai.
Edit this, then rerun the generator.

"technologies": every technology they start with researched.
"laws": the law in each law group (one per group; the comment names the group). A group left out
        keeps the game's default.
"effects": extra vanilla scripted effects run at start (e.g. native conscription).
"tax_level": very_low / low / medium / high / very_high, or None for the game default.
"""

DECENTRALISED = {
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
}
