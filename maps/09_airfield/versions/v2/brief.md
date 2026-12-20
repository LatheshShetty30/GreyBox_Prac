# Airfield: brief

**Map id:** `09_airfield` · **Version:** 2 · **Structure:** 2-site, end-to-end, offset spawns · **Footprint:** 130 x 110 m · **Floor levels:** 0 m

## Theme
Regional airfield: hangars, terminal, fuel depot, taxiways, apron.

## Structural idea (v2)
**End-to-end, offset, long range.** The spawns are 20 m apart sideways. A Hangar (west) and B Hangar (east) are entered from the defender side through back doors at the far ends of the taxiways, not next to spawn. The wide Apron through the middle links both hangars through small taxi doors, with crates breaking its 60 m sightlines. The Terminal and Fuel Depot masses keep the spawns out of sight of each other.

## Tactical identity
Long-range map. A Hangar (west, lower) and B Hangar (east, higher) are reached by long outer roads; the wide Apron through the middle links both hangars through small taxi doors, with crates breaking its 60 m sightlines.

## Spawn safety (design-rules §9, measured by `validate_spec.py`)
- Spawn-to-spawn sightlines: **0** of 25600 eye-height pairs
- Attacker spawn sees into: no site
- def spawn → A Hangar: 4.9 s
- def spawn → B Hangar: 7.0 s
- atk spawn → A Hangar: 12.4 s
- atk spawn → B Hangar: 11.9 s

## Spaces
- **Objective sites:** A Hangar (24 x 36 m, 0 m), B Hangar (26 x 24 m, 0 m)
- **Spawns:** Attacker Spawn and Defender Spawn (hatched on the floor plan)
- **Callouts (18):** Taxiway West, A Back Door, Taxiway East, B Back Door, Gate 3, Apron, A Taxi Door, B Taxi Door, Apron West, Cargo Road, Hangar Row, A Choke, Terminal Road, East Service Road, B Choke, Fuel Lane, Fuel Bend, Fuel Gate

## Versions
- **v2** (current): redesigned after the 2026-12-19 review (spawn safety + variety). See `process-log.md`.
- **v1** (archived in `versions/v1/`): Long-range apron map with spawns facing each other across the open middle (8,644 pairs).

## Source files
- `design.py`: the layout, in metres (u right, v down). Routes are waypoints (`route_mode: "shortest"`).
- `spec.json`: compiled by `tools/greybox/mapgen.py`. Do not edit by hand; edit `design.py` and recompile.
- `renders/floorplan.png`: 2D greyscale floor plan. `renders/checks.png`: spawn sightlines and shortest spawn → site walks. `renders/ue_topdown.png`: UE5 capture.

Original layout, designed for this project. Not based on any shipped map.
