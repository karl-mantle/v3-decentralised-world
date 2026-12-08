# Decentralised World (Victoria 3 mod)

## Paths
- Vanilla game: `C:/Program Files (x86)/Steam/steamapps/common/Victoria 3/game`
- Mod folder (this repo): `C:/Users/Karl Mantle/Documents/Paradox Interactive/Victoria 3/mod/v3-decentralised-world`
- Game logs (read `error.log` after a launch): `C:/Users/Karl Mantle/Documents/Paradox Interactive/Victoria 3/logs`
- Target game version: 1.15.* (game auto-updates; after a patch, regenerate and check the diff for vanilla changes)

## Separate from the Nations panel
This mod is the map: every province starts in a culture-based decentralised tag, and no other country is on the map. It also keeps the colonisation boosts (see Colonisation) and the prosperity and homeland decisions (see Decisions), which moved back here from the panel. The Nations panel (placing recognised and unrecognised nations: their land, laws and technology, nothing else, though it reads this mod's `decentralised_world` variable, below) moved to its own mod and repo, **Add Nations Panel** (`mod/v3-add-nations-panel`). The two are fully independent: neither reads the other's files or data, and nothing here should assume the panel is loaded (or the reverse). Panel changes go in that repo.

## Source of truth
`_tools/generate_decentralised_world.py` generates everything under `common/` and `localization/`, plus `dw_generation_report.txt` and `.metadata/metadata.json`.
`_tools/decentralised_setup.py` holds the decentralised tags' technology, laws, effects and tax level (`DECENTRALISED`). `_tools/state_splits.py` divides chosen states between several decentralised culture tags; see **Split states** below. Both are hand-edited data.
**Never hand-edit generated files.** Change the script (settings are at the top), `decentralised_setup.py` or `state_splits.py`, then regenerate:

```
"C:/Users/Karl Mantle/.local/bin/python3.11.exe" _tools/generate_decentralised_world.py "C:/Program Files (x86)/Steam/steamapps/common/Victoria 3/game" .
```
(`python` on PATH is only the Microsoft Store stub; use the uv-managed Python above.)

The generator needs only the standard library. The map tools (`province_centroids.py`, `preview_splits.py`) need Pillow and numpy, which live in a git-ignored venv at `_tools/.venv` (the uv Python refuses system-wide installs). Recreate it with `python3.11.exe -m venv _tools/.venv` and then `_tools/.venv/Scripts/python.exe -m pip install pillow numpy`.

After regenerating, check the diff of the output and the report.

## Decentralised tags
- **Decentralised**: the culture-based tags made by the generator (DS01, DS02, ...). Tech and laws are based on vanilla decentralised African nations: no technology (vanilla tier 7, the majority), traditional decentralised laws, debt slavery and native conscription 3.
- Exception: states listed in `_tools/state_splits.py` are divided between several decentralised tags (see Split states).
- No other country is on the map at start. Don't use the old Class 1/2/3 or d-tag / c-tag terms.

## Design rules (chosen deliberately; don't change without asking)
- **Britain is vanilla's GBR** (the user went back from playing it as England): `TAG_REPLACEMENTS` (tags swapped everywhere in vanilla history) is empty, so vanilla's GBR history files are no longer overridden.
- **Decentralised tags**: every province goes to the decentralised tag of its state's majority culture (largest culture among all the state's vanilla pops), **one tag per culture worldwide**. The tag's primary culture is that culture, its capital is its state with the most of that culture's pops, its map colour is the culture's colour, its **flag is a solid field of that same colour**, and its name is the culture name in the plural ("Norwegians"; odd plurals go in `DS_NAME_OVERRIDES`). Far-flung same-culture land (Bedouin in Tripoli and Nejd, English in Bermuda) is one country for now; edge cases get handled later.
- All vanilla country history is wiped; the decentralised tags' tech, laws, effects and tax come from `decentralised_setup.py`. All vanilla starting buildings and vanilla claims are wiped.
- Starting diplomacy, treaties, power blocs, armies, lobbies and historical trade are wiped.
- **`decentralised_world` global variable**, set at game start in `common/history/global/zz_dw_global.txt`, so other mods can tell this map is loaded (while it is set, the Nations panel places its All Tags nations on one province instead of their releasable land, and gives every nation it places Frontier Colonisation so it can colonise this map). Keep its name stable.
- **No 1836 historical situation**: global-history journals, events, radicals, debts, modifiers, truces and involvement are stripped (`HISTORY_GLOBAL_DROP`). Generic auto-activating JEs (urbanisation, prestige goods, ideologies) and later tag-specific JEs are left alone.

## Split states (state by state, as the user reviews regions)
- Aim: history-inspired, not exact. Divide states into chunks for the main peoples. Small pops are spread into other sections rather than given their own, to keep the number of split states (and the game's load) down.
- Most states go whole to their majority culture's decentralised tag. A state in `STATE_SPLITS` is divided into culture sections instead. A section can be fixed provinces (`provinces`), a releasable's provinces (`releasable`, from `common/country_creation`), the state's hubs plus their neighbours (`hub_ring`), a small enclave of the n provinces nearest a point (`pocket`), the state's impassable provinces (`impassable`), or every province of some terrain types (`terrain`, e.g. `["jungle"]`), or the provinces vanilla tags held in 1836 (`owners`, e.g. the Pawnee's `PWN`; vanilla's 1836 native nations are the best record of who held what). Every other province is grown into from the anchors over neighbouring provinces (`grow()`), with steps across a terrain change, a mountain edge or a river (`_tools/province_rivers.csv`) costing more (`SPLIT_*_COST`), so borders follow the land instead of running straight between anchors. Anchors are (x, y) in `provinces.png` pixels; province centres and neighbours are in `_tools/province_centroids.csv` and `province_adjacency.csv`, both committed and regenerated only if the map changes.
- Each section belongs to that culture's single worldwide decentralised tag, which is created if needed. Tag numbers are stable: they follow vanilla majority order, then split-only cultures in the pinned `SPLIT_CULTURE_ORDER` list in `state_splits.py` (append-only: add new split-only cultures to its end; a culture that loses its land keeps its place, so the Ashkenazi's DS234 is now a gap). A culture left with no land (the Métis, DS114) loses its tag and leaves a gap. A decentralised capital is the state with most of the culture's pops unless `SPLIT_CAPITALS` in `state_splits.py` pins it (the Karelians' is East Karelia, not the larger Tver pocket; the Armenians' stays Erzurum and the Ossetians' North Ossetia, the Nilotes' the Rift Valley, the Dyula's Kong in the Ivory Coast, the Tiv's the Benue valley, the Equatorial Bantu's South Cameroon, the Herero's Hereroland).
- Pops follow their culture to its section. Other cultures go to the sections listed in `pops` (split by province count), else to `*`, else to the majority culture's section, else are spread over all sections. A `pops` entry can be a dict of shares instead, e.g. `{"afro_american": 0.8, "dixie": 0.2}`. `add_pops` creates pops for peoples vanilla leaves out entirely (e.g. `{"amazonian": 20000}` for Goias's Ge peoples). `convert` changes a culture's pops to another culture in that state first; a dict of shares converts only part of them (e.g. 30% of Alberta's Cree become the Dene/Athabaskans that vanilla leaves out).
- After regenerating, run `_tools/.venv/Scripts/python.exe _tools/preview_splits.py "<game>" [STATE ...]` and look at `_previews/<STATE>.png`, which shows owners, anchors, hubs, water and a coordinate ruler. It works for unsplit states too. Join states with `+` to draw them in one image (`_previews/<FIRST>_to_<LAST>.png`), e.g. to check a section is contiguous across state borders.
- To place anchors from real geography, a quadratic lon/lat to pixel fit over state bounding boxes is accurate to about 5-7 px in the US but only 10-25 px in Mexico and Central America (it is not committed; refit from province centroids if needed). Where the fit is weak, use state hubs (known cities) and a map coloured by state to place anchors.
- **Done so far**: the region-by-region record (which states are split, how, and the 1836 reasoning) is in `_tools/SPLITS.md`. Read the region's entry before changing it, and add to it after reviewing a region.
- **`scratchpad/`** (committed, not used by the generator) holds review maps and helper scripts; see its README. The useful ones: `survey2.py` (a state's vanilla pops by culture and its 1836 owners), `dump2.py` (every province with its 1836 owner and centre), `detail.py` (map coloured by generated owners, labelled with terrain, 1836 owner and province id) and `vown.py` (map coloured by vanilla's 1836 owners). Run them from `scratchpad/` with the venv Python; its images are old snapshots.

## Colonisation (the Frontier Charter)
Any country but a decentralised one that borders a state owned by a decentralised country (colonisable land; vanilla only colonises decentralised land) gets the **Frontier Charter**: `dw_frontier_charter`, or `dw_frontier_charter_unrecognised` for an unrecognised country, which colonises **twice as fast** (`UNRECOGNISED_COLONY_FACTOR`). `dw_frontier_charter_check`, hooked onto vanilla's `on_monthly_pulse_country` through `on_actions = { }` (so vanilla's events there are kept), adds the right one each month, swaps it if the country type changes, and removes it once the country borders no decentralised state. "Borders" is `any_neighbouring_state` from country scope; whether that counts sea neighbours is untested. The user chose this over giving it only to nations placed by the Nations panel, so it works with any way nations appear.

Goal: every centralised country next to decentralised land should actually expand. Vanilla colonial growth is per 1000 incorporated pops (tiny for a one-province country, so it sits at `MIN_BASE_COLONIAL_GROWTH`), and colonies slow down a lot in populous states (`COLONY_SPEED_MALUS_PER_POPULATION_INCREMENT`). The knobs are `COLONY_*` in the script settings: the charter (creation factor, +100% speed, and free Colonial Affairs via `COLONIAL_AFFAIRS_COST_MULT = -1`; the unrecognised charter has twice the creation factor and +300% speed, so twice the rate) plus `common/defines/zz_dw_defines.txt` (for every country: min base growth 0.01, population malus 0.05, per-colony cap `MAX_COLONIAL_GROWTH` 0.04 instead of 0.02). These values were picked by hand, so expect to tune them after playtests.

Playtest (observer, 1836-1895, commit 06dc25d, before the class system, with ~480 centralised one-province states that all had the charter): colonisation worked. 289 of 355 surviving centralised states grew past 5 provinces and decentralised land fell from 31k to 8k provinces. Europe stayed a crowded patchwork (England 9 provinces, France 16), which was accepted as intended.

## Decisions (common/decisions/zz_dw_decisions.txt)
Moved here from the Nations panel, which now only places nations. They are for **every country but a decentralised one** (`NOT = { is_country_type = decentralized }`), however it appeared (placed by the panel, released, formed), the user's choice since this mod can't see the panel's data. The AI always takes them.
- **Embrace Prosperity** (once per country): `PROSPERITY_YEARS` (15) yearly static modifiers `dw_prosperity_N`. Year N = year-1 values × (1 − `PROSPERITY_DECAY`)^(N-1), i.e. 0.9^(N-1) with the current 0.10. The year-1 values are in `PROSPERITY_MODIFIERS`: +150% colony speed, +10 SoL, +1000 minting. The `dw_prosperity_step` on_action swaps the modifier each year.
- **Incorporate Our Lands**: shown while `dw_prosperity_active` (15 years). It incorporates every unincorporated owned state.
- **Claim Our Homelands** (once per country): claims every state region that has a state with `is_homeland_of_country_cultures = ROOT` and isn't owned by the taker.

## Checking a playtest
- Logs rotate (`error.1-5.log`), so after a long run the startup errors are gone. Ask for a short launch to check startup.
- Autosaves (`save games/autosave.v3`) are plain text. Parse them line by line: `provinces=` (province -> `state=`), `country_manager=` (entry id -> `definition="TAG"`) and `states=` (entry id -> `country=`, `region=`). Database entries sit at column 0, and their nested `counters` blocks also have column-0 keys, so don't rely on brace or `\n}` matching.
