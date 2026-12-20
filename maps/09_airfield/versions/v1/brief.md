# Airfield: brief

**Map id:** `09_airfield` · **Structure:** 2-site · **Footprint:** 124 x 110 m · **Floor levels:** 0 m

## Theme
Regional airfield: hangars, runway apron, cargo sheds.

## Tactical identity
Large, open long-range map. Both sites are big hangars; mid is a wide Runway apron with scattered crates that break the long sightlines. Short apron doors link mid to each hangar.

## Spaces
- **Objective sites:** A Hangar (32 x 28 m, 0 m), B Hangar (32 x 28 m, 0 m)
- **Spawns:** Attacker Spawn and Defender Spawn (labelled hatched areas on the floor plan)
- **Callouts (17):** Apron North, A Office, Fuel Depot, B Office, Taxiway North, A Apron Door, B Apron Door, Runway, Taxiway South, A Hangar Door, Cargo West, Terminal West, Hangar Row West, B Hangar Door, Cargo East, Terminal East, Hangar Row East

## Source files
- `design.py`: the layout, in metres (u right, v down, defenders at the top).
- `spec.json`: compiled by `tools/greybox/mapgen.py`. Do not edit by hand; edit `design.py` and recompile.
- `renders/floorplan.png`: 2D greyscale floor plan. `renders/ue_topdown.png`: UE5 capture (after the UE build).

Original layout, designed for this project. Not based on any shipped map.
