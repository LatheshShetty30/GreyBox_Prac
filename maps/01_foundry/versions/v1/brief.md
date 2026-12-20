# Foundry: brief

**Map id:** `01_foundry` · **Structure:** 2-site · **Footprint:** 104 x 104 m · **Floor levels:** 0 m, 1.5 m

## Theme
Steelworks: smelter yard, gantries, conveyor halls.

## Tactical identity
Classic three-lane 2-site map. B is a raised casting floor (+1.5 m) reached by ramps; the open Smelter Yard in mid feeds short side-entries into both sites.

## Spaces
- **Objective sites:** A Site (26 x 22 m, 0 m), B Site (26 x 22 m, 1.5 m)
- **Spawns:** Attacker Spawn and Defender Spawn (labelled hatched areas on the floor plan)
- **Callouts (21):** A Office, Gantry West, A Chute, Slag Pit, Ingot Row, West Dock, A Furnace, Smelter Yard, Ore Lane, Crane Hall, Flue, Pipes, B Kiln, B Kiln, B Conveyor, B Conveyor, B Loft, Gantry East, Coal Store, Mould Row, East Dock

## Source files
- `design.py`: the layout, in metres (u right, v down, defenders at the top).
- `spec.json`: compiled by `tools/greybox/mapgen.py`. Do not edit by hand; edit `design.py` and recompile.
- `renders/floorplan.png`: 2D greyscale floor plan. `renders/ue_topdown.png`: UE5 capture (after the UE build).

Original layout, designed for this project. Not based on any shipped map.
