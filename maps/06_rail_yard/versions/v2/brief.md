# Rail Yard: brief

**Map id:** `06_rail_yard` · **Version:** 2 · **Structure:** 2-site, end-to-end, centred spawns · **Footprint:** 128 x 98 m · **Floor levels:** 0 m

## Theme
Freight yard: long tracks, turntable, engine shed, coal siding.

## Structural idea (v2)
**End-to-end (west → east), centred.** Three long lanes, but the middle Signal Line now ends at the Turntable in front of a solid Engine Shed, so the spawns cannot see each other. The Turntable switches north to A and south to B. A and B sit well forward of the defender spawn (5.0 s and 5.3 s); defenders reach them through the Water Yard, Inspection Pit and Coal Siding.

## Tactical identity
Horizontal map with three long lanes. The north Freight Line ends at A, the south Coal Line at B (bigger, further west). The middle Signal Line feeds the Turntable, which switches north to A and south to B; the Engine Shed behind it is solid.

## Spawn safety (design-rules §9, measured by `validate_spec.py`)
- Spawn-to-spawn sightlines: **0** of 36864 eye-height pairs
- Attacker spawn sees into: no site
- def spawn → A Site: 4.6 s
- def spawn → B Site: 5.2 s
- atk spawn → A Site: 11.2 s
- atk spawn → B Site: 10.5 s

## Spaces
- **Objective sites:** A Site (24 x 22 m, 0 m), B Site (26 x 24 m, 0 m)
- **Spawns:** Attacker Spawn and Defender Spawn (hatched on the floor plan)
- **Callouts (16):** North Track, Freight Line, Water Tower, A Switch, Signal Line, Turntable, B Switch, South Track, Coal Line, B Choke, Depot North, Water Yard, Engine Road, Inspection Pit, Depot South, Coal Siding

## Versions
- **v2** (current): redesigned after the 2026-12-19 review (spawn safety + variety). See `process-log.md`.
- **v1** (archived in `versions/v1/`): Horizontal map with three straight parallel lanes; the middle lane ran spawn to spawn (4,550 pairs) and both sites were **2.1 s** from the defender spawn.

## Source files
- `design.py`: the layout, in metres (u right, v down). Routes are waypoints (`route_mode: "shortest"`).
- `spec.json`: compiled by `tools/greybox/mapgen.py`. Do not edit by hand; edit `design.py` and recompile.
- `renders/floorplan.png`: 2D greyscale floor plan. `renders/checks.png`: spawn sightlines and shortest spawn → site walks. `renders/ue_topdown.png`: UE5 capture.

Original layout, designed for this project. Not based on any shipped map.
