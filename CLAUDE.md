# Decentralised World (Victoria 3 mod)

## Paths
- Vanilla game: `C:/Program Files (x86)/Steam/steamapps/common/Victoria 3/game`
- Mod folder (this repo): `C:/Users/Karl Mantle/Documents/Paradox Interactive/Victoria 3/mod/v3-decentralised-world`
- Game logs (read `error.log` after a launch): `C:/Users/Karl Mantle/Documents/Paradox Interactive/Victoria 3/logs`
- Target game version: 1.15.* (game auto-updates; after a patch, regenerate and check the diff for vanilla changes)

## Source of truth
`_tools/generate_decentralised_world.py` generates everything under `common/` and `localization/`, plus `dw_generation_report.txt`.
`_tools/class_setup.py` holds each class's starting technologies, laws, effects and tax level, and the lists of Class 1 and Class 2 tags. It is hand-edited data: change those lists there.
**Never hand-edit generated files.** Change the script (settings are at the top) or `class_setup.py`, then regenerate:

```
"C:/Users/Karl Mantle/.local/bin/python3.11.exe" _tools/generate_decentralised_world.py "C:/Program Files (x86)/Steam/steamapps/common/Victoria 3/game" .
```
(`python` on PATH is only the Microsoft Store stub; use the uv-managed Python above.)

`_tools/state_splits.py` (hand-edited) divides chosen states between several Class 3 culture tags; see **Split states** below.
The generator needs only the standard library. The map tools (`province_centroids.py`, `preview_splits.py`) need Pillow and numpy, which live in a git-ignored venv at `_tools/.venv` (the uv Python refuses system-wide installs). Recreate it with `python3.11.exe -m venv _tools/.venv` and then `_tools/.venv/Scripts/python.exe -m pip install pillow numpy`.

After regenerating, check the diff of the output and the report.

## Country classes (the only terms used from now on)
- **Class 1**: recognised centralised states. Currently only **England** (`CLASS_1_TAGS`). Tech and laws are based on vanilla Great Britain.
- **Class 2**: unrecognised centralised states. Currently only **Great Qing (CHI)** (`CLASS_2_TAGS`). Tech and laws are based on vanilla Great Qing.
- **Class 3**: the decentralised, culture-based tags made by the generator (DS01, DS02, ...). Tech and laws are based on vanilla decentralised African nations: no technology (vanilla tier 7, the majority), traditional decentralised laws, debt slavery and native conscription 3.
- Exception: states listed in `_tools/state_splits.py` are divided between several Class 3 tags (see Split states).
- No other country is on the map at start. Don't use the old d-tag / c-tag terms.

## Design rules (chosen deliberately; don't change without asking)
- **Class 1 and 2** each hold **one province** in their vanilla capital state (city hub preferred; a tag absent in 1836 takes the first free hub there). They keep **20%** (`CLASS_POP_SHARE`) of their own vanilla pops in that state; a tag absent in 1836 takes 20% of its cultures' pops there (5% of everyone if none live there).
- All Class 1 and 2 tags get the Colonization tech, **Frontier Colonisation**, the `dw_frontier_charter` modifier and an admin building if their class has Bureaucracy. The generator enforces the colonisation part even if `class_setup.py` omits it.
- **Class 1/2 claims**: their capital state, plus all homeland states of every primary culture when the tag is (1) releasable by culture states (not a defined state list) or (2) a union / major formable (e.g. GER would claim all North and South German homelands). Formables with a defined state list (England) claim those states instead; this last case was not specified by the user and is a reasonable default to revisit. All vanilla claims are dropped.
- **England replaces Great Britain** (`TAG_REPLACEMENTS = {"GBR": "ENG"}`): every `c:GBR` / `region_state:GBR` in vanilla history is read as ENG, so England gets Britain's capital province, pops, characters, population, government and AI setup. Its tech and laws come from `class_setup.py`.
- **Class 3**: every province not held by Class 1/2 goes to the Class 3 tag of its state's majority culture (largest culture among all the state's vanilla pops), **one tag per culture worldwide**. The tag's primary culture is that culture, its capital is its state with the most of that culture's pops, its map colour is the culture's colour, its **flag is a solid field of that same colour**, and its name is the culture name in the plural ("Norwegians"; odd plurals go in `DS_NAME_OVERRIDES`). Far-flung same-culture land (Bedouin in Tripoli and Nejd, English in Bermuda) is one country for now; edge cases get handled later.
- All vanilla country history is wiped; every country's tech, laws, effects and tax come from `class_setup.py`. All vanilla starting buildings are wiped.
- Starting diplomacy, treaties, power blocs, armies, lobbies and historical trade are wiped.
- **No 1836 historical situation**: global-history journals, events, radicals, debts, modifiers, truces and involvement are stripped (`HISTORY_GLOBAL_DROP`). Generic auto-activating JEs (urbanisation, prestige goods, ideologies) and later tag-specific JEs are left alone.

## Split states (state by state, as the user reviews regions)
- Aim: history-inspired, not exact. Divide states into chunks for the main peoples. Small pops are spread into other sections rather than given their own, to keep the number of split states (and the game's load) down.
- Most states go whole to their majority culture's Class 3 tag. A state in `STATE_SPLITS` is divided into culture sections instead. A section can be fixed provinces (`provinces`), a releasable's provinces (`releasable`, from `common/country_creation`), the state's hubs plus their neighbours (`hub_ring`), or a small enclave of the n provinces nearest a point (`pocket`). Every other province goes to the culture of its nearest anchor point. Anchors are (x, y) in `provinces.png` pixels; province centres and neighbours are in `_tools/province_centroids.csv` and `province_adjacency.csv`, both committed and regenerated only if the map changes.
- Each section belongs to that culture's single worldwide Class 3 tag, which is created if needed. Tag numbers are stable: they follow vanilla majority order, then split-only cultures in `state_splits.py` order (add new states at the end of that file so no tag is renumbered). A culture left with no land (the Métis, DS114) loses its tag and leaves a gap.
- Pops follow their culture to its section. Other cultures go to the sections listed in `pops` (split by province count), else to `*`, else to the majority culture's section, else are spread over all sections. A `pops` entry can be a dict of shares instead, e.g. `{"afro_american": 0.8, "dixie": 0.2}`. `convert` changes a culture's pops to another culture in that state first.
- After regenerating, run `_tools/.venv/Scripts/python.exe _tools/preview_splits.py "<game>" [STATE ...]` and look at `_previews/<STATE>.png`, which shows owners, anchors, hubs, water and a coordinate ruler. It works for unsplit states too. Join states with `+` to draw them in one image (`_previews/<FIRST>_to_<LAST>.png`), e.g. to check a section is contiguous across state borders.
- To place anchors from real geography, a quadratic lon/lat to pixel fit over US state bounding boxes is accurate to about 5-7 px in the US (it is not committed; refit from province centroids if needed).
- Done so far:
  - **Ontario**: Anglo-Canadians in the south-east and north of Lake Huron, with the Franco-Canadians; Iroquoians in the Grand River valley (4 provinces); Algonquians from the Minnesota border along the whole Lake Superior north shore; Cree in the north; Métis and Sioux as pockets.
  - **New York**: Iroquoians get the Haudenosaunee (IRO) releasable provinces, 24 of them upstate; the Yankees keep the other 11 and all non-Iroquoian pops.
  - **Quebec**: Franco-Canadians in the St Lawrence valley and Gaspé, with the Anglo-Canadians; Cree in the interior and the Gulf north shore; Inuit in Nunavik.
  - **Newfoundland**: Inuit in Labrador; Anglo-Canadians on the island, with the Irish.
  - **New Brunswick** (the Maritimes state): Franco-Canadians in the north of New Brunswick; everything else Anglo-Canadian.
  - **Maine**: Franco-Canadians in the Upper St John valley (3 provinces). Vanilla Maine has no Franco-Canadian pops, so its 16k Anglo-Canadians are converted to Franco-Canadians (`convert`) and live there.
  - **Alberta, Saskatchewan, Manitoba, British Columbia**: Anglo-Canadians on the hub rings; native peoples on the rural land (Alberta: Blackfoot/Sioux south, Cree north; Saskatchewan: Cree, Sioux south; Manitoba: Dene/Athabaskans far north, Cree, Sioux south-west; British Columbia: Salish south, Athabaskans north); Métis spread across the native sections.
  - **US West and Plains**: Washington (Salish west of the Cascades, Nez Perce east); Oregon (Salish west, Paiute east with the Nez Perce pops, a 3-province Yankee pocket at Oregon City); Idaho (Nez Perce north with the Anglo-Canadians, Paiute south with the Yankees); Montana (Salish west, Sioux centre and north-east, Dakota in the Powder River south-east); Wyoming (Salish pocket at Yellowstone, Paiute/Shoshone west, Sioux east); North Dakota (Sioux in the north-west, Dakota the rest); Nebraska (Dakota along the north, Pawnee/Caddoan on the Platte, Sioux south and east); Kansas (Sioux north and east, Caddoan south-west); Minnesota (Algonquian north, Dakota south); Wisconsin and Michigan (Yankees south, Algonquians north; Michigan's Sioux pops go to the Algonquians); Iowa (Dakota north-west with the Algonquian pops, Yankees the rest); Utah (Navajo in the San Juan corner, Paiute); California (an 8-province Mexican pocket at Los Angeles); Arizona (Navajo, Hopi/Pueblo pocket, Apache, O'odham with the Mexicans, Paiute west); New Mexico (a Mexican pocket from Albuquerque to Socorro, Pueblo, Navajo with the Paiute pops, Apache south, Sioux on the eastern plains); Colorado (Ute/Paiute west, Apache south with the Mexicans, Sioux east with the Yankees); Texas (Southerners in Austin's colony and east Texas with the Afro-Americans, a Mexican pocket at San Antonio, Caddoan north-east, Comanche with the Sioux pops, Lipan Apache south, O'odham in the Trans-Pecos); Oklahoma (Cherokee east with the Afro-Americans, Sioux north and west, Caddoan south-west).
  - **Border states and the South**: Missouri (Yankees north of the river and St Louis; Southerners in Little Dixie, the Ozarks and the Bootheel, with the Afro-Americans and Cajuns); Kentucky (Yankees along the Ohio, Southerners the rest with the Afro-Americans); Arkansas (Cherokee north-west); Louisiana (Southerners; Cajuns in New Orleans, the lower river and Acadiana with the Afro-Antilleans); Florida (Muskogeans on vanilla's 5 Seminole provinces).
  - Sioux and Dakota land is laid out so each joins up across state borders: Sioux from Montana and north-west North Dakota down through Wyoming, Colorado, southern Nebraska and Kansas; Dakota from South Dakota into North Dakota, south-east Montana, northern Nebraska and Minnesota.
  - **The Black Belt**: one contiguous Afro-American band through Virginia, North Carolina, South Carolina, Georgia, Alabama, Mississippi, Arkansas, Louisiana and Middle Florida. 80% of each state's Afro-Americans live there (60% in Louisiana); the rest stay with the Southerners.

## Decisions (common/decisions/zz_dw_decisions.txt, on_actions in zz_dw_on_actions.txt)
- Class 1/2 tags get the `dw_centralised` variable in history. A country released by a `dw_centralised` country gets it too, and also gets `dw_frontier_charter` if the releaser has it. The release on_actions hook in through `on_actions = { dw_on_country_released }`, so vanilla on_actions aren't overridden. Revolutions and secessions don't get it.
- **Embrace Prosperity** (`dw_centralised`, once per country, AI always takes it): `PROSPERITY_YEARS` (15) yearly static modifiers `dw_prosperity_N`. Year N = year-1 values × 0.9^(N-1) (`PROSPERITY_DECAY`, multiplicative). The year-1 values are in `PROSPERITY_MODIFIERS`: +150% colony speed, +10 SoL, +1000 minting. The `dw_prosperity_step` on_action swaps the modifier each year.
- **Incorporate Our Lands**: shown while `dw_prosperity_active` (15 years). It incorporates every unincorporated owned state. AI always takes it.
- **Claim Our Homelands** (`dw_centralised`, once, AI always takes it): claims every state region that has a state with `is_homeland_of_country_cultures = ROOT` and isn't owned by the taker.

## Colonisation tuning
Goal: every Class 1/2 country should actually expand. Vanilla colonial growth is per 1000 incorporated pops (tiny for a one-province country, so it sits at `MIN_BASE_COLONIAL_GROWTH`), and colonies slow down a lot in populous states (`COLONY_SPEED_MALUS_PER_POPULATION_INCREMENT`). The knobs are `COLONY_*` in the script settings: the `dw_frontier_charter` modifier (creation factor, +100% speed, and free Colonial Affairs via `COLONIAL_AFFAIRS_COST_MULT = -1`) plus `common/defines/zz_dw_defines.txt` (min base growth 0.01, population malus 0.05, per-colony cap `MAX_COLONIAL_GROWTH` 0.04 instead of 0.02). These values were picked by hand, so expect to tune them after playtests.

Playtest (observer, 1836-1895, commit 06dc25d, before the class system, with ~480 centralised one-province states): colonisation worked. 289 of 355 surviving centralised states grew past 5 provinces and decentralised land fell from 31k to 8k provinces. Europe stayed a crowded patchwork (England 9 provinces, France 16), which was accepted as intended.

## Checking a playtest
- Logs rotate (`error.1-5.log`), so after a long run the startup errors are gone. Ask for a short launch to check startup.
- Autosaves (`save games/autosave.v3`) are plain text. Parse them line by line: `provinces=` (province -> `state=`), `country_manager=` (entry id -> `definition="TAG"`) and `states=` (entry id -> `country=`, `region=`). Database entries sit at column 0, and their nested `counters` blocks also have column-0 keys, so don't rely on brace or `\n}` matching.
