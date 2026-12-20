# Canal: brief

**Map id:** `11_canal` · **Structure:** 3-site · **Footprint:** 126 x 102 m · **Floor levels:** 0 m, 1.5 m

## Theme
Canal district: quays, lock gates, bridges.

## Tactical identity
3-site map split by a canal that crosses the whole map. All three sites are on the defenders' bank; attackers must cross one of five bridges (three main, two footbridges). C is raised (+1.5 m), its bridge is a long gentle ramp.

## Spaces
- **Objective sites:** A Site (26 x 22 m, 0 m), B Site (26 x 18 m, 0 m), C Site (26 x 22 m, 1.5 m)
- **Spawns:** Attacker Spawn and Defender Spawn (labelled hatched areas on the floor plan)
- **Callouts (21):** North Quay West, A Boathouse, Lock Gate, North Quay East, C Lock Keeper, Canal Walk West, Canal Walk East, A Bridge, West Footbridge, B Bridge, East Footbridge, West Promenade, Center Promenade, East Promenade, West Market, East Market, Fish Steps, Rope Lane, West Arcade, Net Lane, East Arcade

## Source files
- `design.py`: the layout, in metres (u right, v down, defenders at the top).
- `spec.json`: compiled by `tools/greybox/mapgen.py`. Do not edit by hand; edit `design.py` and recompile.
- `renders/floorplan.png`: 2D greyscale floor plan. `renders/ue_topdown.png`: UE5 capture (after the UE build).

Original layout, designed for this project. Not based on any shipped map.
