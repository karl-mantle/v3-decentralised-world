# Scratchpad

Working maps and throwaway scripts from the region-by-region 1836 review of `_tools/state_splits.py`.
Nothing here is used by the generator. The scripts import `geo_lib.py`, which has the game and mod
paths hard-coded; run them from this folder with the venv Python (`../_tools/.venv/Scripts/python.exe`).

- `survey2.py <game> SENEGAL GUINEA ...`: each state's vanilla pops by culture and its 1836 owners.
- `dump2.py STATES...`: every province of a state with its 1836 owner and centre.
- `detail.py . out.png STATE_A+STATE_B scale [p]`: map coloured by the generated owners, labelled with
  terrain, 1836 owner and province id (scale 3 or more); `p` uses a contrasting palette.
- `vown.py out.png STATE_A+STATE_B scale`: map coloured by vanilla's 1836 owners.
- `statemap.py`, `hubq.py`, `islands.py`, `terrmap.py`, `zoom.py`: state maps, hubs, islands, terrain.

The images are snapshots taken while reviewing, so many show splits as they were before a fix.
