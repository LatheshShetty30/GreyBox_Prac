# Harbor: brief

**Map id:** `02_harbor` · **Structure:** 2-site · **Footprint:** 120 x 96 m · **Floor levels:** 0 m, 1.5 m

## Theme
Fishing harbour: quays, net lanes, cold stores.

## Tactical identity
Twin mid lanes (Net Lane / Rope Lane) joined by an open Fish Market. A is a wide open pier with a raised deck; B is an enclosed warehouse with one narrow side door.

## Spaces
- **Objective sites:** A Site (30 x 26 m, 0 m), B Site (26 x 24 m, 0 m)
- **Spawns:** Attacker Spawn and Defender Spawn (labelled hatched areas on the floor plan)
- **Callouts (24):** A Deck, A Fishery, Upper Quay, A Boardwalk, Boat Shed, Rope Walk, West Jetty, A Nets, Bait Shop, Quay Front, Harbor Master, Net Lane, Rope Lane, Fish Market, Lower Quay, Slipway, B Office, Upper Quay East, B Cold Room, B Loading Bay, Container Stack, Ice House, Crate Alley, East Jetty

## Source files
- `design.py`: the layout, in metres (u right, v down, defenders at the top).
- `spec.json`: compiled by `tools/greybox/mapgen.py`. Do not edit by hand; edit `design.py` and recompile.
- `renders/floorplan.png`: 2D greyscale floor plan. `renders/ue_topdown.png`: UE5 capture (after the UE build).

Original layout, designed for this project. Not based on any shipped map.
