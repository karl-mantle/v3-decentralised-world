# Decentralised World (Victoria 3 mod)

## Paths
- Vanilla game: `C:/Program Files (x86)/Steam/steamapps/common/Victoria 3/game`
- Mod folder (this repo): `C:/Users/Karl Mantle/Documents/Paradox Interactive/Victoria 3/mod/v3-decentralised-world`
- Game logs (read `error.log` after a launch): `C:/Users/Karl Mantle/Documents/Paradox Interactive/Victoria 3/logs`
- Target game version: 1.15.* (game auto-updates; after a patch, regenerate and check the diff for vanilla changes)

## Source of truth
`_tools/generate_decentralised_world.py` generates everything under `common/` and `localization/`, plus `dw_generation_report.txt`.
**Never hand-edit generated files.** Change the script (settings are at the top), then regenerate:

```
"C:/Users/Karl Mantle/.local/bin/python3.11.exe" _tools/generate_decentralised_world.py "C:/Program Files (x86)/Steam/steamapps/common/Victoria 3/game" .
```
(`python` on PATH is only the Microsoft Store stub; use the uv-managed Python above.)

After regenerating, check the diff of the output and the report.

## Design rules (chosen deliberately; don't change without asking)
- Vanilla decentralised tags (d-tags) keep their vanilla land, pops and buildings.
- Every other starting tag (c-tag) keeps **one province** in its capital state (city hub preferred), starts with Frontier Colonisation and a flat colonisation bonus.
- The rest of each state goes to a new DS tag, **one per culture worldwide** (DS01, DS02, ...). A state's DS land goes to the tag of the state's majority culture (largest culture among its vanilla non-d-tag pops). The tag's primary culture is that culture, its capital is its state with the most of that culture's pops, its colour is the culture's colour, and its name is the culture name in the plural ("Norwegians"; odd plurals go in `DS_NAME_OVERRIDES`). Far-flung same-culture land (Bedouin in Tripoli and Nejd, English in Bermuda) is one country for now; edge cases get handled later.
- In states with a vanilla d-tag, c-tag land is "colonial" if the owner's primary cultures aren't homeland cultures there; **colonial land goes back to the largest d-tag** in that state. Core land goes to the DS tag.
- C-tags keep **20%** (`C_TAG_POP_SHARE`) of their own vanilla pops in the capital state; everything else goes to the new landowner.
- C-tags keep **vanilla tech**, laws and characters.
- **Releasables become one-province nations too**: every tag not present at start, except formables (anything in `common/country_formation`, majors and minors) and decentralised/dynamic tags. Each takes its capital state's city hub, or the next free province if an existing or new c-tag holds the hub. The province comes from the DS tag or d-tag there, which always keeps at least one province. Tech, laws, tax and pop wealth are copied from the province's vanilla c-tag owner. They take 20% of their own cultures' pops in that state (5% of everyone if none of their cultures live there). Same colonisation package as other c-tags.
- **England replaces Great Britain** (`TAG_REPLACEMENTS = {"GBR": "ENG"}`): every `c:GBR` / `region_state:GBR` in vanilla history is read as ENG, so England gets Britain's province, pops, tech, laws, characters, government and AI setup. Vanilla history files that mention GBR are overridden with the swap.
- **Ireland, Zimbabwe and Bengal** are the formables that spawn like releasables (`FORMABLES_AS_RELEASABLES`). Zimbabwe starts DS-style (`NEW_TAGS_DS_STYLE`) rather than copying Portugal. Other formables were reviewed and left out because their peoples already have smaller tags; Kirgizia and Tajikistan are the remaining candidates if more are wanted.
- DS tags copy vanilla decentralised nations (Noongar, Hehe, Maasai): tier-6 tech, principality, traditional politics. Keep them matching vanilla d-tags.
- **Claims**: all vanilla claims are dropped. Each c-tag claims its own capital state, plus the states of its historical extent whose majority culture is one of its primary cultures. For a starting tag the extent is the states it owned in vanilla (England: the English states plus Bermuda; Prussia: 11 North German states; Hohenzollern: just Württemberg). For a releasable it is every state where its culture is the majority (Estonia: Tallinn and Tartu). This is deliberately culture-wide even for releasables sharing a big nation's culture (Shanxi claims all Han states).
- Starting diplomacy, treaties, power blocs, armies, lobbies and historical trade are wiped.
- **No 1836 historical situation**: journal entries and scripted events started from vanilla country/global history are stripped (`HISTORY_*_DROP`), as are the global-history radicals, debts, modifiers, truces and involvement. Generic auto-activating JEs (urbanisation, prestige goods, ideologies) and later tag-specific JEs are left alone. Identity variables, ideologies, tech and laws stay.

## Terms
- c-tag = centralised nation (recognised, unrecognised, colonial, company). d-tag = vanilla decentralised nation. DS tag = new decentralised nation made by the generator (one per majority culture). DS tags and d-tags work the same way in-game.

## Colonisation tuning
Goal: every c-tag, including European ones like GBR, should actually expand. Vanilla colonial growth is per 1000 incorporated pops (tiny for a one-province c-tag, so it sits at `MIN_BASE_COLONIAL_GROWTH`), and colonies slow down a lot in populous states (`COLONY_SPEED_MALUS_PER_POPULATION_INCREMENT`). The knobs are `COLONY_*` in the script settings: the `dw_frontier_charter` modifier (creation factor, +100% speed, and free Colonial Affairs via `COLONIAL_AFFAIRS_COST_MULT = -1`) plus `common/defines/zz_dw_defines.txt` (min base growth 0.01, population malus 0.05, per-colony cap `MAX_COLONIAL_GROWTH` 0.04 instead of 0.02). These values were picked by hand, so expect to tune them after playtests.

Playtest (observer, 1836-1895, commit 06dc25d): colonisation works. 289 of 355 surviving c-tags grew past 5 provinces, DS land fell from 31k to 8k provinces, and leftovers are mostly Arctic, Canada and Russia. Europe stays a crowded patchwork of small c-tags (England 9 provinces, France 16). **That is accepted as intended**, so don't add Europe-specific boosts unless asked.

## Checking a playtest
- Logs rotate (`error.1-5.log`), so after a long run the startup errors are gone. Ask for a short launch to check startup.
- Autosaves (`save games/autosave.v3`) are plain text. Parse them line by line: `provinces=` (province -> `state=`), `country_manager=` (entry id -> `definition="TAG"`) and `states=` (entry id -> `country=`, `region=`). Database entries sit at column 0, and their nested `counters` blocks also have column-0 keys, so don't rely on brace or `\n}` matching.
