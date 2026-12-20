# Harbor: brief

**Map id:** `02_harbor` · **Version:** 2 · **Structure:** 2-site, end-to-end, offset spawns · **Footprint:** 118 x 88 m · **Floor levels:** 0 m

## Theme
Fishing harbour: quays, fish market, pier, cold-store warehouse.

## Structural idea (v2)
**End-to-end, offset (west → east).** The harbour basin is a solid mass in the middle, so every route bends round the water. Attackers go by the north quay to the open A Pier, or by the cannery to the enclosed B Warehouse. The Fish Market south of the basin is the only short cut, with a slipway up to A and a dog-leg crate alley into B.

## Tactical identity
West-to-east map with offset spawns. The basin blocks the middle: attackers go round it by the north quay to the open A Pier or by the cannery to the enclosed B Warehouse. The Fish Market south of the basin is the only short cut, with a slipway up to A and a crate alley into B.

## Spawn safety (design-rules §9, measured by `validate_spec.py`)
- Spawn-to-spawn sightlines: **0** of 37632 eye-height pairs
- Attacker spawn sees into: no site
- def spawn → A Pier: 4.6 s
- def spawn → B Warehouse: 4.9 s
- atk spawn → A Pier: 9.9 s
- atk spawn → B Warehouse: 9.7 s

## Spaces
- **Objective sites:** A Pier (22 x 16 m, 0 m), B Warehouse (24 x 24 m, 0 m)
- **Spawns:** Attacker Spawn and Defender Spawn (hatched on the floor plan)
- **Callouts (14):** Rope Walk, North Quay, Nets, Slipway, Harbour Master, Bait Street, Fish Market, Fish Hall, Upper Gallery, Lower Quay, Cannery Row, Boat Lane, Crate Alley, Ice House

## Versions
- **v2** (current): redesigned after the 2026-12-19 review (spawn safety + variety). See `process-log.md`.
- **v1** (archived in `versions/v1/`): Defenders top, attackers bottom, twin mid lanes around an open Fish Market, mirrored sites.

## Source files
- `design.py`: the layout, in metres (u right, v down). Routes are waypoints (`route_mode: "shortest"`).
- `spec.json`: compiled by `tools/greybox/mapgen.py`. Do not edit by hand; edit `design.py` and recompile.
- `renders/floorplan.png`: 2D greyscale floor plan. `renders/checks.png`: spawn sightlines and shortest spawn → site walks. `renders/ue_topdown.png`: UE5 capture.

Original layout, designed for this project. Not based on any shipped map.
