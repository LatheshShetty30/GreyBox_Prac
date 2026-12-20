# Observatory: brief

**Map id:** `03_observatory` · **Structure:** 3-site · **Footprint:** 112 x 100 m · **Floor levels:** 0 m, 3 m

## Theme
Hilltop observatory: dome core, terraces, archive halls.

## Tactical identity
3-site map around a solid dome core with a ring corridor. B is a raised fortress terrace (+3 m) beside the defender spawn, reached by attackers only via two long ring ramps.

## Spaces
- **Objective sites:** B Site (28 x 12 m, 3 m), A Site (24 x 24 m, 0 m), C Site (24 x 24 m, 0 m)
- **Spawns:** Attacker Spawn and Defender Spawn (labelled hatched areas on the floor plan)
- **Callouts (24):** Upper Gallery, B West Balcony, B East Balcony, Ring North, Ring West, Ring East, Ring South, West Terrace, A Archive, A Telescope Hall, A Garden, Courtyard West, West Walk, West Cloister, West Arcade, East Terrace, C Library, C Lens Room, C Orchard, Courtyard East, East Walk, East Cloister, East Arcade, Planetarium Steps

## Source files
- `design.py`: the layout, in metres (u right, v down, defenders at the top).
- `spec.json`: compiled by `tools/greybox/mapgen.py`. Do not edit by hand; edit `design.py` and recompile.
- `renders/floorplan.png`: 2D greyscale floor plan. `renders/ue_topdown.png`: UE5 capture (after the UE build).

Original layout, designed for this project. Not based on any shipped map.
