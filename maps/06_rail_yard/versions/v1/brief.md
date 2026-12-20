# Rail Yard: brief

**Map id:** `06_rail_yard` · **Structure:** 2-site · **Footprint:** 124 x 92 m · **Floor levels:** 0 m

## Theme
Freight yard: long tracks, turntable, engine sheds.

## Tactical identity
Horizontal map with three very long parallel lanes. A is at the far end of the north track, B at the far end of the south track; the central Turntable connects to both sites through short switches. Two crossovers let attackers change lane mid-way.

## Spaces
- **Objective sites:** A Site (26 x 24 m, 0 m), B Site (26 x 24 m, 0 m)
- **Spawns:** Attacker Spawn and Defender Spawn (labelled hatched areas on the floor plan)
- **Callouts (16):** Marshalling Yard, North Track, Freight Line, Water Tower, Tower Cut, South Track, Coal Line, Sand Hopper, Hopper Cut, Signal Line, Turntable, A Switch, B Switch, Depot North, Depot South, Engine Shed

## Source files
- `design.py`: the layout, in metres (u right, v down, defenders at the top; this map is rotated: attackers left, defenders right).
- `spec.json`: compiled by `tools/greybox/mapgen.py`. Do not edit by hand; edit `design.py` and recompile.
- `renders/floorplan.png`: 2D greyscale floor plan. `renders/ue_topdown.png`: UE5 capture (after the UE build).

Original layout, designed for this project. Not based on any shipped map.
