# Market: brief

**Map id:** `10_market` · **Structure:** 2-site · **Footprint:** 100 x 102 m · **Floor levels:** 0 m

## Theme
Old-town bazaar: narrow alleys, stalls, archways.

## Tactical identity
Dense alley map with the most route options in the set: two parallel alleys into each site, cross-lanes behind mid, and side alleys from the central Bazaar. Narrow 4-5 m chokes.

## Spaces
- **Objective sites:** A Site (24 x 22 m, 0 m), B Site (24 x 22 m, 0 m)
- **Spawns:** Attacker Spawn and Defender Spawn (labelled hatched areas on the floor plan)
- **Callouts (23):** Lantern Street, A Teahouse, A Copper Alley, A Rug Alley, Fish Stalls, West Gate, Pigeon Lane, A Archway, Scribe Alley, Pottery Lane, Bazaar, Well Alley, Carpet Alley, Silk Street, B Dye Works, B Brass Alley, B Lamp Alley, Fruit Stalls, East Gate, Cat Lane, B Archway, Glass Alley, Bead Lane

## Source files
- `design.py`: the layout, in metres (u right, v down, defenders at the top).
- `spec.json`: compiled by `tools/greybox/mapgen.py`. Do not edit by hand; edit `design.py` and recompile.
- `renders/floorplan.png`: 2D greyscale floor plan. `renders/ue_topdown.png`: UE5 capture (after the UE build).

Original layout, designed for this project. Not based on any shipped map.
