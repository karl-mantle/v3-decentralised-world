# Decentralised World (Victoria 3 mod)

## Paths
- Vanilla game: `C:/Program Files (x86)/Steam/steamapps/common/Victoria 3/game`
- Mod folder (this repo): `C:/Users/Karl Mantle/Documents/Paradox Interactive/Victoria 3/mod/v3-decentralised-world`
- Game logs (read `error.log` after a launch): `C:/Users/Karl Mantle/Documents/Paradox Interactive/Victoria 3/logs`
- Target game version: 1.12.*

## Source of truth
`_tools/generate_decentralised_world.py` generates everything under `common/` and `localization/`, plus `dw_generation_report.txt`.
**Never hand-edit generated files.** Change the script (settings are at the top), then regenerate:

```
python _tools/generate_decentralised_world.py "C:/Program Files (x86)/Steam/steamapps/common/Victoria 3/game" .
```

After regenerating, check the diff of the output and the report.

## Design rules (chosen deliberately; don't change without asking)
- Vanilla decentralised tags (d-tags) keep their vanilla land, pops and buildings.
- Every other starting tag (c-tag) keeps **one province** in its capital state (city hub preferred), starts with Frontier Colonisation and a flat colonisation bonus.
- The rest of each state goes to a new DS tag (DS01, DS02, ...; one per state), named after the state, with the state's homeland cultures as primary cultures.
- In states with a vanilla d-tag, c-tag land is "colonial" if the owner's primary cultures aren't homeland cultures there; **colonial land goes back to the largest d-tag** in that state. Core land goes to the DS tag.
- C-tags keep **20%** (`C_TAG_POP_SHARE`) of their own vanilla pops in the capital state; everything else goes to the new landowner.
- C-tags keep **vanilla tech** and laws.
- Starting diplomacy, treaties, power blocs, armies, lobbies, historical trade and c-tag characters are wiped.
