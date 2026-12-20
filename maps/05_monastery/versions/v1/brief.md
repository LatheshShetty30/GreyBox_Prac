# Monastery: brief

**Map id:** `05_monastery` · **Structure:** 2-site · **Footprint:** 104 x 104 m · **Floor levels:** 0 m, 1.5 m, 3 m, 4.5 m

## Theme
Mountain monastery: terraces, cloister, long stairs.

## Tactical identity
A climbing map: attackers start at 0 m, mid cloister is +1.5 m, both sites +3 m, defenders +4.5 m. Every attack is uphill; long stair ramps are the main entries.

## Spaces
- **Objective sites:** A Site (26 x 24 m, 3 m), B Site (26 x 24 m, 3 m)
- **Spawns:** Attacker Spawn and Defender Spawn (labelled hatched areas on the floor plan)
- **Callouts (17):** Bell Walk, A Scriptorium, A Terrace, Orchard, West Gate, Lower Road West, Herb Garden, Cloister Court, Prayer Steps, Pilgrim Road, Abbot Walk, B Refectory, B Terrace, Vineyard, East Gate, Lower Road East, Well

## Source files
- `design.py`: the layout, in metres (u right, v down, defenders at the top).
- `spec.json`: compiled by `tools/greybox/mapgen.py`. Do not edit by hand; edit `design.py` and recompile.
- `renders/floorplan.png`: 2D greyscale floor plan. `renders/ue_topdown.png`: UE5 capture (after the UE build).

Original layout, designed for this project. Not based on any shipped map.
