# Cistern: brief

**Map id:** `07_cistern` · **Structure:** 2-site · **Footprint:** 88 x 92 m · **Floor levels:** 0 m

## Theme
Underground waterworks: tunnels, tanks, valve halls.

## Tactical identity
Compact close-quarters map: 4 m tunnels, small sites, two parallel entries into each site from a shared tank room. Fast timings by design.

## Spaces
- **Objective sites:** A Site (20 x 18 m, 0 m), B Site (20 x 18 m, 0 m)
- **Spawns:** Attacker Spawn and Defender Spawn (labelled hatched areas on the floor plan)
- **Callouts (21):** Valve Hall, A Pump Room, A Culvert, A Main Tunnel, A Pipe, Settling Tank, West Gallery, Inlet West, Grate West, Reservoir, Overflow, Sluice, Drain Hall, B Filter Room, B Culvert, B Main Tunnel, B Pipe, Sediment Tank, East Gallery, Inlet East, Grate East

## Source files
- `design.py`: the layout, in metres (u right, v down, defenders at the top).
- `spec.json`: compiled by `tools/greybox/mapgen.py`. Do not edit by hand; edit `design.py` and recompile.
- `renders/floorplan.png`: 2D greyscale floor plan. `renders/ue_topdown.png`: UE5 capture (after the UE build).

Original layout, designed for this project. Not based on any shipped map.
