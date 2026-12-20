# Quarry: brief

**Map id:** `04_quarry` · **Version:** 2 · **Structure:** 2-site, diagonal spawns · **Footprint:** 106 x 94 m · **Floor levels:** 0 m, 1.5 m, 4.5 m

## Theme
Open-cut quarry: rim roads, crusher, spoil heaps, a central ridge.

## Structural idea (v2)
**Diagonal.** Attackers north-west, defenders south-east. Both sites are pits (0 m) cut into a +1.5 m rim: A on the east rim, B on the south rim. The +4.5 m Ridge fills the centre, blocks the spawn-to-spawn line and drops into both pits. Attackers either walk the long rim roads round the outside or take the Ridge through the middle.

## Tactical identity
Diagonal map. A pit sits on the east rim, B pit on the south rim; attackers walk the long rim roads round the outside or take the Ridge (+4.5 m) through the middle, which overlooks both pits and drops into each.

## Spawn safety (design-rules §9, measured by `validate_spec.py`)
- Spawn-to-spawn sightlines: **0** of 24192 eye-height pairs
- Attacker spawn sees into: no site
- def spawn → A Pit: 4.8 s
- def spawn → B Pit: 4.8 s
- atk spawn → A Pit: 9.9 s
- atk spawn → B Pit: 11.0 s

## Spaces
- **Objective sites:** A Pit (26 x 20 m, 0 m), B Pit (24 x 22 m, 0 m)
- **Spawns:** Attacker Spawn and Defender Spawn (hatched on the floor plan)
- **Callouts (10):** North Rim, Weighbridge, Crusher, East Haul, West Rim, Spoil Heap, South Haul, Ridge Path, The Ridge, Workshop

## Versions
- **v2** (current): redesigned after the 2026-12-19 review (spawn safety + variety). See `process-log.md`.
- **v1** (archived in `versions/v1/`): Defenders top, attackers bottom, two sunken pits mirrored left and right, a ridge in the middle in line with both spawns.

## Source files
- `design.py`: the layout, in metres (u right, v down). Routes are waypoints (`route_mode: "shortest"`).
- `spec.json`: compiled by `tools/greybox/mapgen.py`. Do not edit by hand; edit `design.py` and recompile.
- `renders/floorplan.png`: 2D greyscale floor plan. `renders/checks.png`: spawn sightlines and shortest spawn → site walks. `renders/ue_topdown.png`: UE5 capture.

Original layout, designed for this project. Not based on any shipped map.
